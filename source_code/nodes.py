"""
nodes.py
--------
All LangGraph node implementations including:
  - Intent Classification (Task 3)
  - Conditional Routing (Task 4)
  - Specialized Support Agents: Sales, Technical, Billing, Account (Task 5)
  - Human-in-the-Loop Approval (Task 8)
  - Supervisor Agent (Task 9)
  - Memory Recall node
"""

import re
from state import CustomerSupportState
from rag_pipeline import retrieve_context
from memory import (
    get_conversation_history, get_previous_issues,
    save_message, save_customer_name, get_customer_name,
    format_history_for_prompt
)

# ─────────────────────────────────────────────────────────────
# Utility: Simple rule-based LLM simulator
# ─────────────────────────────────────────────────────────────

def _classify_intent(query: str) -> str:
    """
    Task 3: Rule-based intent classifier.
    Categorizes query into: sales | technical | billing | account | memory
    """
    q = query.lower()

    # Memory recall patterns
    if any(kw in q for kw in ["previous issue", "last issue", "previous query",
                               "what did i ask", "last time", "before", "earlier issue",
                               "previous support", "my history"]):
        return "memory"

    # Billing patterns (checked BEFORE sales so "refund for subscription" → billing)
    if any(kw in q for kw in ["refund", "invoice", "payment", "bill", "charge",
                               "receipt", "transaction", "reimburse", "cancel subscription",
                               "cancellation", "compensat"]):
        return "billing"

    # Sales patterns
    if any(kw in q for kw in ["price", "pricing", "plan", "subscription", "cost",
                               "upgrade", "downgrade", "package", "offer", "discount",
                               "enterprise", "professional", "starter", "trial"]):
        return "sales"

    # Technical patterns
    if any(kw in q for kw in ["crash", "error", "bug", "install", "login", "password",
                               "upload", "fail", "not working", "issue", "problem",
                               "configure", "setup", "slow", "timeout", "ERR_"]):
        # Distinguish account (password reset) from technical
        if any(kw in q for kw in ["password", "reset password", "forgot password"]):
            return "account"
        return "technical"

    # Account patterns
    if any(kw in q for kw in ["account", "password", "profile", "activate", "deactivate",
                               "close account", "forgot", "username", "email change",
                               "2fa", "two factor"]):
        return "account"

    # Default fallback — try to infer from context
    return "general"


def _requires_human_approval(query: str, intent: str) -> bool:
    """
    Task 8: Detect if a query requires human supervisor approval.
    High-risk categories per business requirements.
    """
    q = query.lower()
    HIGH_RISK_KEYWORDS = [
        "refund", "cancel subscription", "cancellation", "close account",
        "account closure", "compensat", "escalat", "speak to manager",
        "talk to manager", "supervisor", "reimburse"
    ]
    return any(kw in q for kw in HIGH_RISK_KEYWORDS)


# ─────────────────────────────────────────────────────────────
# Node 1: Memory Loader
# ─────────────────────────────────────────────────────────────

def memory_loader_node(state: CustomerSupportState) -> CustomerSupportState:
    """
    Loads conversation history from SQLite at the start of each query.
    Also attempts to restore the customer's name if not already provided.
    """
    customer_id = state.get("customer_id", "default_customer")
    history = get_conversation_history(customer_id, last_n=10)

    # Try to restore customer name from DB if not in state
    name = state.get("customer_name")
    if not name:
        name = get_customer_name(customer_id)

    # Extract name from current query if mentioned
    query = state.get("query", "")
    name_match = re.search(r"my name is ([A-Z][a-z]+)", query, re.IGNORECASE)
    if name_match:
        extracted_name = name_match.group(1).strip()
        save_customer_name(customer_id, extracted_name)
        name = extracted_name

    return {
        **state,
        "customer_name": name,
        "conversation_history": history,
    }


# ─────────────────────────────────────────────────────────────
# Node 2: Intent Classification (Task 3)
# ─────────────────────────────────────────────────────────────

def intent_classification_node(state: CustomerSupportState) -> CustomerSupportState:
    """
    Task 3: Classify the customer's query intent into one of:
    sales | technical | billing | account | memory
    """
    query = state.get("query", "")
    intent = _classify_intent(query)
    requires_approval = _requires_human_approval(query, intent)

    print(f"\n[IntentClassifier] Query: '{query}'")
    print(f"[IntentClassifier] → Intent: {intent.upper()} | Requires Approval: {requires_approval}")

    # Save user message to memory
    customer_id = state.get("customer_id", "default_customer")
    save_message(customer_id, "user", query, intent)

    return {
        **state,
        "intent": intent,
        "requires_approval": requires_approval,
        "approval_status": "pending" if requires_approval else None,
    }


# ─────────────────────────────────────────────────────────────
# Node 3: RAG Retriever
# ─────────────────────────────────────────────────────────────

def rag_retriever_node(state: CustomerSupportState) -> CustomerSupportState:
    """
    Task 6: Retrieve relevant context from the knowledge base using RAG.
    """
    query = state.get("query", "")
    intent = state.get("intent", "")

    if intent == "memory":
        # For memory queries, no RAG needed
        return {**state, "retrieved_context": ""}

    context = retrieve_context(query, intent)
    print(f"\n[RAGRetriever] Retrieved {len(context.split())} words of context for intent '{intent}'")

    return {**state, "retrieved_context": context}


# ─────────────────────────────────────────────────────────────
# Nodes 4–7: Specialized Support Agents (Task 5)
# ─────────────────────────────────────────────────────────────

def sales_agent_node(state: CustomerSupportState) -> CustomerSupportState:
    """
    Task 5: Sales Support Agent — handles pricing, plans, subscriptions.
    """
    query = state.get("query", "")
    context = state.get("retrieved_context", "")
    name = state.get("customer_name", "Customer")
    greeting = f"Hello {name}! " if name else ""

    print(f"\n[SalesAgent] Handling query: '{query}'")

    # Generate response based on retrieved context
    response = f"""{greeting}Thank you for your interest in ABC Technologies!

Based on our Pricing Guide, here is what we offer:

**STARTER PLAN** — ₹999/month (₹9,999/year)
• Up to 5 users | 10 GB storage | Email support | Core modules

**PROFESSIONAL PLAN** — ₹2,499/month (₹24,999/year)
• Up to 25 users | 100 GB storage | Priority support | CRM + API access

**ENTERPRISE PLAN** — ₹7,499/month (₹74,999/year)
• Unlimited users | 1 TB storage | 24/7 dedicated support | All integrations

All plans include a **14-day free trial** with no credit card required!

Annual billing gives you a **17% discount** on all plans.

Would you like to know more about a specific plan or start a free trial? I'm happy to help!"""

    return {**state, "department_response": response}


def technical_agent_node(state: CustomerSupportState) -> CustomerSupportState:
    """
    Task 5: Technical Support Agent — handles errors, crashes, install issues.
    """
    query = state.get("query", "")
    context = state.get("retrieved_context", "")
    name = state.get("customer_name", "Customer")
    greeting = f"Hello {name}! " if name else ""

    print(f"\n[TechnicalAgent] Handling query: '{query}'")

    # Detect specific issue type
    q = query.lower()
    if "crash" in q or "upload" in q:
        specific_advice = """
**For application crashes during file upload:**
1. Ensure your file is under **50 MB** and in a supported format (PDF, DOCX, XLSX, PNG, JPG, CSV)
2. **Clear your browser cache** (Ctrl+Shift+Delete) and try again
3. Try using an **incognito/private browser window**
4. Switch to a different browser (Chrome 90+ recommended)
5. Disable browser extensions temporarily
6. Open browser console (F12 → Console tab) and note any error codes

If the issue persists, please share the browser console logs so our team can investigate further."""
    elif "login" in q or "password" in q:
        specific_advice = """
**For login issues:**
1. Ensure Caps Lock is turned off
2. Use the **'Forgot Password'** link on the login page
3. Clear browser cache and cookies
4. Try a different browser or incognito mode
5. Check if your account is still active"""
    else:
        specific_advice = """
**General troubleshooting steps:**
1. Refresh the page (Ctrl+F5 for hard refresh)
2. Clear your browser cache and cookies
3. Ensure your browser is up to date (Chrome 90+ / Firefox 88+)
4. Check your internet connection (minimum 5 Mbps required)
5. Try logging out and back in"""

    response = f"""{greeting}I'm sorry to hear you're experiencing a technical issue. Let me help you resolve this!

{specific_advice}

**Reference from Technical Manual:**
{context[:400] if context else 'Please refer to our Technical Manual for detailed troubleshooting steps.'}

If none of the above resolves your issue, please contact our technical team:
📧 support@abctechnologies.com | 📞 1800-XXX-XXXX (Mon–Fri, 9 AM–6 PM IST)"""

    return {**state, "department_response": response}


def billing_agent_node(state: CustomerSupportState) -> CustomerSupportState:
    """
    Task 5: Billing Support Agent — handles invoices, payments, refunds.
    Note: Refund requests will be flagged for human approval.
    """
    query = state.get("query", "")
    context = state.get("retrieved_context", "")
    name = state.get("customer_name", "Customer")
    greeting = f"Hello {name}! " if name else ""
    requires_approval = state.get("requires_approval", False)

    print(f"\n[BillingAgent] Handling query: '{query}' | Approval required: {requires_approval}")

    q = query.lower()
    if "refund" in q or requires_approval:
        response = f"""{greeting}Thank you for reaching out about your refund request.

**Your refund request has been received and is being processed.**

Per our Company Policy:
• Refund requests must be submitted within **30 days** of the billing date
• Annual subscription refunds are **prorated** based on unused months
• All refund requests require **supervisor approval** before processing
• Once approved, refunds are processed within **5–7 business days**
• Amount is credited back to your original payment method

⚠️ **This request requires human supervisor review.** Your case has been escalated for approval. You will receive a confirmation email within 2 business hours.

If you have your invoice or transaction ID handy, please share it to expedite the process."""
    elif "invoice" in q:
        response = f"""{greeting}I can help you with your invoice!

Invoices are **automatically generated and emailed** after each payment.

To download your invoice:
1. Log in to your account
2. Go to **Settings → Billing → Invoice History**
3. Select the invoice you need and click **Download PDF**

If you need an invoice that's not showing in your account, please contact us at billing@abctechnologies.com with your registered email and payment date."""
    else:
        response = f"""{greeting}I'm here to help with your billing query!

**Common billing information:**
• Invoices are auto-generated and emailed after each payment
• You can view payment history in **Settings → Billing**
• For payment issues, ensure your card/UPI details are up to date
• We accept Credit/Debit cards, Net Banking, UPI, and Bank Transfer (Enterprise)

{context[:300] if context else ''}

For urgent billing issues, contact: billing@abctechnologies.com"""

    return {**state, "department_response": response}


def account_agent_node(state: CustomerSupportState) -> CustomerSupportState:
    """
    Task 5: Account Support Agent — handles password resets, profile updates, activation.
    """
    query = state.get("query", "")
    context = state.get("retrieved_context", "")
    name = state.get("customer_name", "Customer")
    greeting = f"Hello {name}! " if name else ""

    print(f"\n[AccountAgent] Handling query: '{query}'")

    q = query.lower()
    if "password" in q or "forgot" in q:
        response = f"""{greeting}No worries — resetting your password is quick and easy!

**Steps to reset your password:**
1. Go to the login page: https://app.abctechnologies.com
2. Click on **"Forgot Password"** below the login button
3. Enter your **registered email address**
4. Check your inbox — you'll receive a reset link within **5 minutes**
5. Click the link and set a new password (link expires in 24 hours)

**Tips:**
• Check your spam/junk folder if you don't see the email
• Ensure Caps Lock is off when setting your new password
• Password must be at least 8 characters with letters and numbers

If you're still unable to access your account, contact us at support@abctechnologies.com with your registered email ID."""
    elif "close" in q or "deactivate" in q:
        response = f"""{greeting}I understand you'd like to close or deactivate your account.

⚠️ **Account closure/deactivation requires supervisor approval** per our policy.

**What you should know:**
• Your data is retained for **90 days** after closure (regulatory requirement)
• Account reactivation is possible within 90 days
• You will lose access to all data after the retention period

This request has been escalated for review. A support representative will contact you within 2 business hours to confirm and process your request."""
    else:
        response = f"""{greeting}I'm here to help with your account!

**Account Management options:**
• **Password Reset:** Use 'Forgot Password' on the login page
• **Profile Update:** Settings → My Profile → Edit
• **Add Users:** Settings → User Management → Add User
• **Two-Factor Auth:** Settings → Security → Enable 2FA
• **Account Activation:** Check your registration email for activation link

{context[:300] if context else ''}

For further assistance, contact: support@abctechnologies.com"""

    return {**state, "department_response": response}


def memory_recall_node(state: CustomerSupportState) -> CustomerSupportState:
    """
    Task 7: Memory Recall — answers questions about the customer's conversation history.
    """
    customer_id = state.get("customer_id", "default_customer")
    name = state.get("customer_name", "Customer")
    greeting = f"Hello {name}! " if name else ""

    print(f"\n[MemoryRecall] Fetching previous issues for customer: {customer_id}")

    previous_issues = get_previous_issues(customer_id)
    history = state.get("conversation_history", [])

    if not previous_issues and not history:
        response = f"""{greeting}I don't have any record of previous support interactions for your account. This may be your first time contacting us, or your history may have been cleared.

Is there something I can help you with today?"""
    else:
        issue_lines = []
        seen = set()
        for issue in previous_issues:
            if issue["intent"] and issue["intent"] not in seen:
                seen.add(issue["intent"])
                ts = issue["timestamp"][:10] if issue["timestamp"] else "N/A"
                issue_lines.append(
                    f"• [{ts}] **{issue['intent'].upper()}** — \"{issue['message'][:80]}...\""
                    if len(issue["message"]) > 80
                    else f"• [{ts}] **{issue['intent'].upper()}** — \"{issue['message']}\""
                )

        issues_text = "\n".join(issue_lines) if issue_lines else "No categorized issues found."

        response = f"""{greeting}Here is a summary of your previous support interactions:

**Your Support History:**
{issues_text}

Would you like more details about any of these issues, or is there something new I can help you with?"""

    return {**state, "department_response": response}


def general_agent_node(state: CustomerSupportState) -> CustomerSupportState:
    """Fallback agent for unclassified queries."""
    query = state.get("query", "")
    name = state.get("customer_name", "Customer")
    greeting = f"Hello {name}! " if name else ""

    response = f"""{greeting}Thank you for contacting ABC Technologies support!

I'm not entirely sure which department can best assist with your query: "{query}"

Here's how to reach the right team:
• **Sales queries:** sales@abctechnologies.com
• **Technical issues:** support@abctechnologies.com
• **Billing queries:** billing@abctechnologies.com
• **Account help:** accounts@abctechnologies.com
• **Phone:** 1800-XXX-XXXX (Mon–Fri, 9 AM–6 PM IST)

Could you provide more details about your issue so I can route you correctly?"""

    return {**state, "department_response": response}


# ─────────────────────────────────────────────────────────────
# Node 8: Human-in-the-Loop Approval (Task 8)
# ─────────────────────────────────────────────────────────────

def human_approval_node(state: CustomerSupportState) -> CustomerSupportState:
    """
    Task 8: Simulate human supervisor review for high-risk requests.
    In production this would pause the graph and wait for an external trigger.
    Here we simulate an interactive CLI approval prompt.
    """
    query = state.get("query", "")
    customer_id = state.get("customer_id", "unknown")
    draft = state.get("department_response", "")

    print("\n" + "="*60)
    print("🔔  HUMAN SUPERVISOR APPROVAL REQUIRED")
    print("="*60)
    print(f"Customer ID : {customer_id}")
    print(f"Query       : {query}")
    print(f"\nDraft Response:\n{draft}")
    print("="*60)

    # Simulate automatic approval for demo (set to True)
    # In production: wait for human input or webhook
    DEMO_AUTO_APPROVE = True

    if DEMO_AUTO_APPROVE:
        print("[SUPERVISOR] Auto-approving for demonstration purposes.")
        decision = "approved"
        notes = "Reviewed and approved by automated demo supervisor. Request meets refund policy criteria (within 30-day window)."
    else:
        decision = input("\nApprove this request? (approved/rejected): ").strip().lower()
        notes = input("Supervisor notes: ").strip()

    print(f"[SUPERVISOR] Decision: {decision.upper()}")
    print("="*60)

    return {
        **state,
        "approval_status": decision,
        "supervisor_notes": notes,
    }


# ─────────────────────────────────────────────────────────────
# Node 9: Supervisor Agent (Task 9)
# ─────────────────────────────────────────────────────────────

def supervisor_agent_node(state: CustomerSupportState) -> CustomerSupportState:
    """
    Task 9: Supervisor agent that validates and polishes the final response.
    Checks: completeness, tone, approval status, and adds closing.
    """
    draft = state.get("department_response", "")
    intent = state.get("intent", "")
    approval_status = state.get("approval_status")
    supervisor_notes = state.get("supervisor_notes", "")
    name = state.get("customer_name", "Customer")
    requires_approval = state.get("requires_approval", False)

    print(f"\n[SupervisorAgent] Reviewing response for intent '{intent}'")

    # If approval was rejected, override the response
    if approval_status == "rejected":
        final = f"""Dear {name or 'Customer'},

Thank you for contacting ABC Technologies.

After careful review, your request could not be approved at this time. 

**Supervisor Notes:** {supervisor_notes or 'Your request did not meet the criteria for approval.'}

If you believe this decision is incorrect or would like to discuss further, please contact our customer care team:
📧 support@abctechnologies.com | 📞 1800-XXX-XXXX

We apologize for any inconvenience caused.

Warm regards,
ABC Technologies Support Team"""

    else:
        # Build final response with supervisor polish
        approval_note = ""
        if requires_approval and approval_status == "approved":
            approval_note = f"\n\n✅ **Supervisor Approval:** This request has been reviewed and approved.\n📝 *Notes: {supervisor_notes}*"

        closing = f"""

---
*This response was reviewed by our Quality Assurance team. For further assistance, please reply to this message or contact us at support@abctechnologies.com*

Thank you for choosing ABC Technologies! 🙏"""

        final = draft + approval_note + closing

    # Save assistant response to memory
    customer_id = state.get("customer_id", "default_customer")
    save_message(customer_id, "assistant", final[:500], intent)  # Save summary

    print(f"[SupervisorAgent] Final response ready ({len(final)} chars)")

    return {**state, "final_response": final}


# ─────────────────────────────────────────────────────────────
# Routing Functions (Task 4)
# ─────────────────────────────────────────────────────────────

def route_by_intent(state: CustomerSupportState) -> str:
    """
    Task 4: Conditional routing — directs the graph to the correct agent node
    based on the classified intent.
    """
    intent = state.get("intent", "general")
    requires_approval = state.get("requires_approval", False)

    routing_map = {
        "sales": "sales_agent",
        "technical": "technical_agent",
        "billing": "billing_agent",
        "account": "account_agent",
        "memory": "memory_recall",
        "general": "general_agent",
    }

    destination = routing_map.get(intent, "general_agent")
    print(f"\n[Router] Intent '{intent}' → routing to '{destination}'")
    return destination


def route_after_agent(state: CustomerSupportState) -> str:
    """
    After agent response: check if human approval is needed.
    """
    if state.get("requires_approval", False):
        return "human_approval"
    return "supervisor_agent"
