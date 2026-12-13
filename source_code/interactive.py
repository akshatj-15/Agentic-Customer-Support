"""
interactive.py
--------------
Interactive mode — customer types queries live in the terminal.
"""

from workflow import get_app
from memory import init_db

BANNER = """
╔══════════════════════════════════════════════════════════════════════╗
║      ABC Technologies — AI Customer Support System                  ║
║      Powered by LangGraph | Type your query below                   ║
╚══════════════════════════════════════════════════════════════════════╝
"""

def get_customer_id():
    """Ask for customer ID at the start of the session."""
    print("\nEnter your Customer ID (or press Enter for 'CUST_GUEST'): ", end="")
    cid = input().strip()
    return cid if cid else "CUST_GUEST"


def run_interactive():
    init_db()
    app = get_app()

    print(BANNER)
    print("  ✅ System ready.\n")

    customer_id = get_customer_id()
    customer_name = None

    print(f"\n  Session started for: {customer_id}")
    print("  Type your query and press Enter.")
    print("  Type 'exit' or 'quit' to end the session.\n")
    print("─" * 70)

    while True:
        print()
        user_input = input("  You: ").strip()

        if not user_input:
            continue

        if user_input.lower() in ["exit", "quit", "bye"]:
            print("\n  Thank you for contacting ABC Technologies. Goodbye! 👋\n")
            break

        # Build state
        state = {
            "customer_id":          customer_id,
            "customer_name":        customer_name,
            "query":                user_input,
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

        print("\n  [Processing your query...]\n")

        # Run through LangGraph workflow
        result = app.invoke(state)

        # Update name for session
        if result.get("customer_name"):
            customer_name = result["customer_name"]

        # Show final response
        print("─" * 70)
        print(f"  🤖 Support Agent [{result.get('intent','').upper()}]:\n")
        print(result.get("final_response", "Sorry, something went wrong."))
        print("─" * 70)


if __name__ == "__main__":
    run_interactive()
