-- ============================================================
-- memory_schema.sql
-- SQLite Memory Schema — ABC Technologies Customer Support System
-- Task 7: SQLite-based Memory Implementation
-- ============================================================

-- Table 1: conversation history per customer
CREATE TABLE IF NOT EXISTS conversations (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id TEXT    NOT NULL,           -- e.g. "CUST_001"
    role        TEXT    NOT NULL,           -- "user" or "assistant"
    message     TEXT    NOT NULL,           -- message content
    intent      TEXT,                       -- classified intent: sales / technical / billing / account / memory
    timestamp   TEXT    NOT NULL            -- ISO-8601 datetime string
);

-- Index for fast per-customer lookups
CREATE INDEX IF NOT EXISTS idx_conversations_customer
    ON conversations(customer_id, id);

-- Table 2: customer profile (name, last seen)
CREATE TABLE IF NOT EXISTS customer_profiles (
    customer_id   TEXT PRIMARY KEY,
    customer_name TEXT,                     -- extracted name, e.g. "David"
    last_seen     TEXT                      -- ISO-8601 datetime of last interaction
);

-- ============================================================
-- Example queries used by memory.py
-- ============================================================

-- Save a message:
-- INSERT INTO conversations (customer_id, role, message, intent, timestamp)
-- VALUES ('CUST_004', 'user', 'I need a refund.', 'billing', '2025-06-26T10:00:00');

-- Get last 10 messages for a customer:
-- SELECT role, message, intent, timestamp
-- FROM conversations WHERE customer_id = 'CUST_004'
-- ORDER BY id DESC LIMIT 10;

-- Get all distinct past issues:
-- SELECT DISTINCT intent, message, timestamp
-- FROM conversations
-- WHERE customer_id = 'CUST_004' AND role = 'user' AND intent IS NOT NULL
-- ORDER BY id ASC;

-- Upsert customer name:
-- INSERT INTO customer_profiles (customer_id, customer_name, last_seen)
-- VALUES ('CUST_004', 'David', '2025-06-26T10:00:00')
-- ON CONFLICT(customer_id) DO UPDATE SET
--     customer_name = excluded.customer_name,
--     last_seen = excluded.last_seen;
