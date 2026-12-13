"""
workflow.py
-----------
Task 1: LangGraph workflow design for the Customer Support Automation System.
Builds and compiles the StateGraph with all nodes and edges.
"""

from langgraph.graph import StateGraph, END

from state import CustomerSupportState
from nodes import (
    memory_loader_node,
    intent_classification_node,
    rag_retriever_node,
    sales_agent_node,
    technical_agent_node,
    billing_agent_node,
    account_agent_node,
    memory_recall_node,
    general_agent_node,
    human_approval_node,
    supervisor_agent_node,
    route_by_intent,
    route_after_agent,
)


def build_workflow():
    """
    Task 1: Build and compile the LangGraph StateGraph.

    Workflow:
        START
          │
          ▼
        memory_loader          ← Load SQLite history
          │
          ▼
        intent_classification  ← Classify: sales/technical/billing/account/memory
          │
          ▼
        rag_retriever          ← Fetch relevant context from knowledge base
          │
          ▼ (conditional routing by intent)
         ┌──────────────────────────────────────┐
         │       │          │        │      │    │
         ▼       ▼          ▼        ▼      ▼    ▼
       sales  technical  billing  account  memory  general
         │       │          │        │      │    │
         └───────────────────────────────────────┘
                              │
                    (conditional: requires approval?)
                         ┌────┴────┐
                         ▼         ▼
                   human_approval  supervisor_agent
                         │
                         ▼
                   supervisor_agent
                         │
                         ▼
                        END
    """

    # ── Create the graph ──────────────────────────────────────
    graph = StateGraph(CustomerSupportState)

    # ── Register all nodes ───────────────────────────────────
    graph.add_node("memory_loader",         memory_loader_node)
    graph.add_node("intent_classification", intent_classification_node)
    graph.add_node("rag_retriever",         rag_retriever_node)
    graph.add_node("sales_agent",           sales_agent_node)
    graph.add_node("technical_agent",       technical_agent_node)
    graph.add_node("billing_agent",         billing_agent_node)
    graph.add_node("account_agent",         account_agent_node)
    graph.add_node("memory_recall",         memory_recall_node)
    graph.add_node("general_agent",         general_agent_node)
    graph.add_node("human_approval",        human_approval_node)
    graph.add_node("supervisor_agent",      supervisor_agent_node)

    # ── Define edges ─────────────────────────────────────────

    # Entry point → memory → intent classification → RAG
    graph.set_entry_point("memory_loader")
    graph.add_edge("memory_loader",         "intent_classification")
    graph.add_edge("intent_classification", "rag_retriever")

    # RAG → conditional routing by intent (Task 4)
    graph.add_conditional_edges(
        "rag_retriever",
        route_by_intent,
        {
            "sales_agent":     "sales_agent",
            "technical_agent": "technical_agent",
            "billing_agent":   "billing_agent",
            "account_agent":   "account_agent",
            "memory_recall":   "memory_recall",
            "general_agent":   "general_agent",
        }
    )

    # All agents → conditional: approval needed? (Task 8)
    for agent in ["sales_agent", "technical_agent", "billing_agent",
                  "account_agent", "memory_recall", "general_agent"]:
        graph.add_conditional_edges(
            agent,
            route_after_agent,
            {
                "human_approval":  "human_approval",
                "supervisor_agent": "supervisor_agent",
            }
        )

    # Human approval → supervisor
    graph.add_edge("human_approval", "supervisor_agent")

    # Supervisor → END
    graph.add_edge("supervisor_agent", END)

    # ── Compile ──────────────────────────────────────────────
    app = graph.compile()
    return app


# Module-level compiled app (singleton)
_app = None

def get_app():
    global _app
    if _app is None:
        _app = build_workflow()
    return _app
