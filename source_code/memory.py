"""
memory.py
---------
SQLite-based memory to store and retrieve customer conversation history.
"""

import sqlite3
import json
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "memory.db")


def init_db():
    """Initialize the SQLite database and create tables if they don't exist."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id TEXT    NOT NULL,
            role        TEXT    NOT NULL,   -- 'user' or 'assistant'
            message     TEXT    NOT NULL,
            intent      TEXT,               -- classified intent for this turn
            timestamp   TEXT    NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customer_profiles (
            customer_id   TEXT PRIMARY KEY,
            customer_name TEXT,
            last_seen     TEXT
        )
    """)
    conn.commit()
    conn.close()


def save_message(customer_id: str, role: str, message: str, intent: str = None):
    """Persist a single message (user or assistant) to the database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO conversations (customer_id, role, message, intent, timestamp)
        VALUES (?, ?, ?, ?, ?)
    """, (customer_id, role, message, intent, datetime.now().isoformat()))
    conn.commit()
    conn.close()


def save_customer_name(customer_id: str, customer_name: str):
    """Upsert the customer's name into the profiles table."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO customer_profiles (customer_id, customer_name, last_seen)
        VALUES (?, ?, ?)
        ON CONFLICT(customer_id) DO UPDATE SET
            customer_name = excluded.customer_name,
            last_seen     = excluded.last_seen
    """, (customer_id, customer_name, datetime.now().isoformat()))
    conn.commit()
    conn.close()


def get_customer_name(customer_id: str) -> str:
    """Retrieve the stored name for a customer, or None if not found."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT customer_name FROM customer_profiles WHERE customer_id = ?",
        (customer_id,)
    )
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else None


def get_conversation_history(customer_id: str, last_n: int = 10) -> list:
    """
    Retrieve the last N messages for a customer.
    Returns a list of dicts: [{"role": ..., "message": ..., "intent": ..., "timestamp": ...}]
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT role, message, intent, timestamp
        FROM conversations
        WHERE customer_id = ?
        ORDER BY id DESC
        LIMIT ?
    """, (customer_id, last_n))
    rows = cursor.fetchall()
    conn.close()
    # Reverse so oldest message is first
    history = [
        {"role": r[0], "message": r[1], "intent": r[2], "timestamp": r[3]}
        for r in reversed(rows)
    ]
    return history


def get_previous_issues(customer_id: str) -> list:
    """
    Return a summary of all past intents/issues for a customer.
    Used when the customer asks 'What was my previous issue?'
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT DISTINCT intent, message, timestamp
        FROM conversations
        WHERE customer_id = ? AND role = 'user' AND intent IS NOT NULL
        ORDER BY id ASC
    """, (customer_id,))
    rows = cursor.fetchall()
    conn.close()
    return [{"intent": r[0], "message": r[1], "timestamp": r[2]} for r in rows]


def format_history_for_prompt(history: list) -> str:
    """Convert history list into a readable string for injecting into prompts."""
    if not history:
        return "No previous conversation history."
    lines = []
    for entry in history:
        lines.append(f"[{entry['timestamp'][:19]}] {entry['role'].upper()}: {entry['message']}")
    return "\n".join(lines)


# Auto-initialize DB on import
init_db()
