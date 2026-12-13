# AI-Powered Customer Support Automation System
### Assignment 2

---

## Project Overview

This project implements an **AI-Powered Customer Support Automation System** for ABC Technologies using **LangGraph**. The system intelligently classifies customer queries, routes them to appropriate support departments, retrieves relevant information from a knowledge base (RAG), maintains customer memory using SQLite, and escalates critical requests to a human supervisor.

---

## Architecture

```
Customer Query
      │
      ▼
[memory_loader] ── Load SQLite conversation history
      │
      ▼
[intent_classification] ── Classify: sales / technical / billing / account / memory
      │
      ▼
[rag_retriever] ── Retrieve relevant context from knowledge base
      │
      ▼ (conditional routing)
 ┌────┬────────┬────────┬──────────┬────────┐
 │    │        │        │          │        │
sales technical billing  account  memory  general
 │    │        │        │          │        │
 └────┴────────┴────────┴──────────┴────────┘
                      │
           (requires_approval?)
            ┌──────── ┴ ────────┐
            ▼                   ▼
     [human_approval]    [supervisor_agent]
            │
            ▼
     [supervisor_agent]
            │
            ▼
          END
```

---

## Project Structure

```
customer_support_system/
├── main.py               # Task 10: Demo with all 5 sample queries
├── workflow.py           # Task 1: LangGraph workflow (StateGraph)
├── state.py              # Task 2: CustomerSupportState TypedDict
├── nodes.py              # Tasks 3,4,5,8,9: All node implementations
├── rag_pipeline.py       # Task 6: RAG retrieval pipeline
├── memory.py             # Task 7: SQLite memory (read/write)
├── knowledge_base.py     # Company documents for RAG
├── memory.db             # SQLite database (auto-created on run)
└── README.md             # This file
```

---

## Task Mapping

| Task | File(s) | Description |
|------|---------|-------------|
| Task 1 | `workflow.py` | LangGraph StateGraph workflow design |
| Task 2 | `state.py` | `CustomerSupportState` TypedDict |
| Task 3 | `nodes.py` → `intent_classification_node` | Intent classifier |
| Task 4 | `nodes.py` → `route_by_intent()` | Conditional routing |
| Task 5 | `nodes.py` → `*_agent_node` | 4 specialized support agents |
| Task 6 | `rag_pipeline.py` + `knowledge_base.py` | RAG pipeline |
| Task 7 | `memory.py` | SQLite-based memory |
| Task 8 | `nodes.py` → `human_approval_node` | HITL approval |
| Task 9 | `nodes.py` → `supervisor_agent_node` | Supervisor QA agent |
| Task 10 | `main.py` | 5 demo queries |

---

## Setup Instructions

### Prerequisites
- Python 3.9+
- pip

### Installation

```bash
# Clone or extract the project
cd customer_support_system

# Install dependencies
pip install langgraph langchain langchain-community --break-system-packages
```

### Running the Demo

```bash
python interactive.py
```

This will run all 5 demonstration queries and display:
- Intent classification results
- RAG retrieval
- Agent responses
- Human-in-the-loop approval (Query 4)
- Memory recall (Query 5)
- SQLite memory state
- Routing summary table

---

## Demo Queries & Expected Routing

| # | Query | Expected Route |
|---|-------|---------------|
| 1 | "What are the pricing plans available?" | → Sales Agent |
| 2 | "I forgot my account password." | → Account Agent |
| 3 | "My application crashes when I upload a file." | → Technical Agent |
| 4 | "I need a refund for my annual subscription." | → Billing + Human Approval |
| 5 | "What was my previous support issue?" | → Memory Recall |

---

## Features

### Intent Classification (Task 3)
- Rule-based keyword classifier
- Categories: `sales`, `technical`, `billing`, `account`, `memory`
- Billing takes priority over sales (refund > subscription)

### Conditional Routing (Task 4)
- `route_by_intent()` returns the correct agent node name
- LangGraph `add_conditional_edges` wires the routing

### Specialized Agents (Task 5)
- **Sales Agent**: Pricing plans, subscription info, trial details
- **Technical Agent**: Crash fixes, install issues, error codes
- **Billing Agent**: Refunds, invoices, payment issues
- **Account Agent**: Password reset, profile, activation

### RAG Pipeline (Task 6)
- Local TF-IDF keyword retriever over 4 company documents
- Intent-augmented queries for better retrieval
- No external embedding API needed

### SQLite Memory (Task 7)
- Two tables: `conversations` and `customer_profiles`
- Saves every user + assistant message with intent tag
- Query 5 recalls history from Query 4 (same customer ID)

### Human-in-the-Loop (Task 8)
- Triggered for: refunds, cancellations, account closures, compensation, escalations
- Supervisor sees: customer ID, query, and draft response
- Demo uses auto-approve; production would pause graph for real human input

### Supervisor Agent (Task 9)
- Validates all responses before sending to customer
- Adds approval notes if HITL was triggered
- Overrides with rejection message if supervisor rejects
- Adds QA footer to all responses

---

## Knowledge Base Documents
1. **Company Policy Document** — Refund, cancellation, closure, compensation policies
2. **Pricing Guide** — Starter, Professional, Enterprise plans with pricing
3. **Technical Manual** — System requirements, install guide, error codes, troubleshooting
4. **FAQ Document** — Common questions across all departments

---

## SQLite Schema

```sql
CREATE TABLE conversations (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id TEXT    NOT NULL,
    role        TEXT    NOT NULL,   -- 'user' or 'assistant'
    message     TEXT    NOT NULL,
    intent      TEXT,
    timestamp   TEXT    NOT NULL
);

CREATE TABLE customer_profiles (
    customer_id   TEXT PRIMARY KEY,
    customer_name TEXT,
    last_seen     TEXT
);
```

---

