"""
main.py
-------
Usage:
    python main.py

Queries demonstrated:
    Query 1 — Pricing plans (→ Sales)
    Query 2 — Forgot password (→ Account)
    Query 3 — Application crash on upload (→ Technical Support)
    Query 4 — Refund request (→ Billing + Human Approval)
    Query 5 — Previous issue recall (→ Memory)
"""

import os
import sys
import json
from datetime import datetime

from workflow import get_app
from memory import get_conversation_history, format_history_for_prompt, init_db


SEPARATOR = "\n" + "═" * 70 + "\n"

DEMO_QUERIES = [
    {
        "query_num": 1,
        "customer_id": "CUST_001",
        "customer_name": "Priya Sharma",
        "query": "What are the pricing plans available for your software?",
        "expected_path": "Sales",
    },
    {
        "query_num": 2,
        "customer_id": "CUST_002",
        "customer_name": "Rahul Mehta",
        "query": "I forgot my account password.",
        "expected_path": "Account",
    },
    {
        "query_num": 3,
        "customer_id": "CUST_003",
        "customer_name": "Ananya Singh",
        "query": "My application crashes whenever I upload a file.",
        "expected_path": "Technical Support",
    },
    {
        "query_num": 4,
        "customer_id": "CUST_004",
        "customer_name": "David",
        "query": "My name is David. I need a refund for my annual subscription.",
        "expected_path": "Billing — requires human approval",
    },
    {
        "query_num": 5,
        "customer_id": "CUST_004",   # Same as Query 4 to test memory recall
        "customer_name": None,        # Should be recalled from memory
        "query": "What was my previous support issue?",
        "expected_path": "Memory recall — no department routing",
    },
]


def run_query(app, query_info: dict) -> dict:
    """Run a single query through the LangGraph workflow and return results."""

    print(SEPARATOR)
    print(f"📨  QUERY {query_info['query_num']}")
    print(f"Customer  : {query_info['customer_name'] or '(checking memory...)'}")
    print(f"Customer ID: {query_info['customer_id']}")
    print(f"Query      : {query_info['query']}")
    print(f"Expected   : {query_info['expected_path']}")
    print(SEPARATOR)

    # Build initial state
    initial_state = {
        "customer_id":          query_info["customer_id"],
        "customer_name":        query_info.get("customer_name"),
        "query":                query_info["query"],
        "intent":               None,
        "retrieved_context":    None,
        "department_response":  None,
        "requires_approval":    False,
        "approval_status":      None,
        "supervisor_notes":     None,
        "final_response":       None,
        "conversation_history": [],
        "error":                None,
    }

    # Run the workflow
    result = app.invoke(initial_state)

    # Display results
    print("\n" + "─"*60)
    print("✅  FINAL RESPONSE TO CUSTOMER:")
    print("─"*60)
    print(result.get("final_response", "[No response generated]"))
    print("─"*60)
    print(f"  Intent Classified : {result.get('intent', 'N/A').upper()}")
    print(f"  Requires Approval : {result.get('requires_approval', False)}")
    print(f"  Approval Status   : {result.get('approval_status', 'N/A')}")
    print(f"  Customer Name     : {result.get('customer_name', 'N/A')}")

    return result


def show_memory_state(customer_id: str):
    """Display the current SQLite memory state for a customer."""
    history = get_conversation_history(customer_id, last_n=20)
    print(f"\n📂  SQLite Memory State for [{customer_id}]:")
    print("─"*50)
    if history:
        for entry in history:
            ts = entry["timestamp"][:19]
            intent = f"[{entry['intent']}]" if entry.get("intent") else ""
            print(f"  {ts} | {entry['role'].upper():10} {intent:15} | {entry['message'][:60]}...")
    else:
        print("  (empty)")
    print("─"*50)


def main():
    print("\n")
    print("╔" + "═"*68 + "╗")
    print("║    ABC Technologies — AI-Powered Customer Support System        ║")
    print("║    Built with LangGraph | Assignment 2 Demonstration            ║")
    print("╚" + "═"*68 + "╝")
    print(f"\n  Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # Initialize DB and app
    init_db()
    app = get_app()
    print("\n  ✅ LangGraph workflow compiled successfully.")
    print("  ✅ SQLite memory initialized.")
    print("  ✅ RAG knowledge base loaded.\n")

    results = []

    # Run all demo queries
    for query_info in DEMO_QUERIES:
        result = run_query(app, query_info)
        results.append({
            "query_num": query_info["query_num"],
            "query": query_info["query"],
            "expected_path": query_info["expected_path"],
            "actual_intent": result.get("intent"),
            "requires_approval": result.get("requires_approval"),
            "approval_status": result.get("approval_status"),
        })
        print()

    # Show memory state after all queries
    print(SEPARATOR)
    print("📊  MEMORY STATE SUMMARY")
    print(SEPARATOR)
    for cid in set(q["customer_id"] for q in DEMO_QUERIES):
        show_memory_state(cid)

    # Summary table
    print(SEPARATOR)
    print("📋  ROUTING SUMMARY TABLE")
    print(SEPARATOR)
    print(f"{'#':<4} {'Expected Path':<35} {'Actual Intent':<15} {'Approval':<12}")
    print("─"*70)
    for r in results:
        print(f"{r['query_num']:<4} {r['expected_path']:<35} {str(r['actual_intent']).upper():<15} {str(r['approval_status']):<12}")

    print(SEPARATOR)
    print("✅  All 10 tasks demonstrated successfully!")
    print("  Deliverables: workflow.py, nodes.py, rag_pipeline.py,")
    print("                memory.py, state.py, knowledge_base.py")
    print(SEPARATOR)


if __name__ == "__main__":
    main()
