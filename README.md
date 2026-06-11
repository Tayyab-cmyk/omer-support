# SupportAI — AI-Powered Customer Support Agent

<div align="center">

**A production-ready LangGraph Customer Support Agent built with Groq + Streamlit**

[![LangGraph](https://img.shields.io/badge/LangGraph-0.3+-blueviolet)](https://langchain-ai.github.io/langgraph/)
[![Groq](https://img.shields.io/badge/Groq-LLaMA_3.3_70B-orange)](https://console.groq.com)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.35+-red)](https://streamlit.io)
[![Python](https://img.shields.io/badge/Python-3.11+-blue)](https://python.org)

</div>

---

## Problem Statement

Customer support operations face a dual challenge: **speed** and **quality**. Simple
FAQ questions should be answered instantly; complex billing disputes or technical emergencies
need a human expert. Without intelligent routing, agents waste time on trivial queries while
critical issues get lost in queues.

**SupportAI** solves this by using a LangGraph conditional workflow that:
1. Classifies every incoming request using structured LLM output
2. Routes it to the appropriate support node (FAQ / Billing / Technical)
3. Self-evaluates answer quality in a retry loop (up to 3 attempts)
4. Escalates unresolvable or complex cases to human agents with a ticket ID

---

## Workflow Type: Conditional

This project implements a **CONDITIONAL WORKFLOW** — the primary LangGraph pattern for
real-world production agents.

```
START
  │
  ▼
classify_request          ← llm.with_structured_output(ClassificationOutput)
  │
  ▼
analyze_complexity        ← records classification into conversation history
  │
  ▼ [category_router] — CONDITIONAL EDGE
  ├── FAQ       ──────────────────────► faq_resolver      (FAQ tool + LLM)
  ├── Billing   ──────────────────────► billing_support   (policy tool + LLM)
  ├── Technical ──────────────────────► technical_support (web search + LLM)
  ├── Account   ──────────────────────► billing_support
  ├── Refund    ──────────────────────► billing_support
  ├── Complaint ──────────────────────► escalation_decision
  └── Other     ──────────────────────► technical_support
                                              │
                          ◄─────────────────┘
                          │
                          ▼
                  response_generator        ← llm.with_structured_output(SupportResponse)
                          │
                          ▼
                  quality_checker           ← llm.with_structured_output(QualityCheckOutput)
                          │
                          ▼ [quality_router] — CONDITIONAL EDGE (RETRY LOOP)
                          ├── low score + retry < 3 ──────► response_generator (loop)
                          └── adequate OR retry ≥ 3 ──────► escalation_decision
                                                                    │
                                                    ▼ [escalation_router] — CONDITIONAL EDGE
                                                    ├── escalate ──► human_escalation ──► END
                                                    └── done ──────────────────────────► END
```

---

## LangGraph Features Used

| Feature | Implementation |
|---------|---------------|
| **State Management** | `SupportState(TypedDict)` with `Annotated[List, operator.add]` reducer for `conversation_history` |
| **Meaningful Nodes** | 9 nodes: `classify_request`, `analyze_complexity`, `faq_resolver`, `billing_support`, `technical_support`, `response_generator`, `quality_checker`, `escalation_decision`, `human_escalation` |
| **Conditional Workflow** | 3 conditional edges: category router, quality retry loop, escalation router |
| **Retry Loop** | `quality_checker → response_generator` loop, capped at `MAX_RETRIES = 3` |
| **Structured Output** | `llm.with_structured_output()` for `ClassificationOutput`, `SupportResponse`, `QualityCheckOutput` |
| **Tool Integration** | 4 tools: `faq_search_tool`, `policy_tool`, `web_search_tool`, `ticket_generator_tool` |
| **Memory** | `MemorySaver()` + `thread_id` for per-conversation persistence |
| **Human Escalation** | Auto-escalation rules + LLM decision + ticket generation |
| **Graph Visualization** | `draw_mermaid_png()` → `flowchart/support_graph.png` |

---

## Repository Structure

```
customer_support_agent/
│
├── app.py                    ← Streamlit dashboard (main entry point)
├── graph.py                  ← LangGraph StateGraph assembly
├── state.py                  ← SupportState TypedDict
├── models.py                 ← Pydantic output schemas
├── prompts.py                ← Prompt builders for each node
├── llm.py                    ← Groq LLM factory (ChatGroq)
├── nodes.py                  ← Re-export shim (backward compat)
├── tools.py                  ← Re-export shim (backward compat)
│
├── nodes/
│   ├── __init__.py
│   ├── classify.py           ← classify_request, analyze_complexity
│   ├── faq.py                ← faq_resolver, response_generator
│   ├── billing.py            ← billing_support
│   ├── technical.py          ← technical_support
│   └── escalation.py         ← quality_checker, escalation_decision, human_escalation
│
├── tools/
│   ├── __init__.py
│   ├── faq_tool.py           ← FAQ knowledge base (25+ Q&A pairs)
│   ├── policy_tool.py        ← Company policy documents
│   ├── search_tool.py        ← DuckDuckGo web search
│   └── ticket_tool.py        ← TICKET-YYYY-XXXX generator
│
├── flowchart/
│   └── support_graph.png     ← Auto-generated graph visualization
│
├── slides/                   ← Presentation slides
├── agent.ipynb               ← Jupyter notebook demo
├── README.md
├── requirements.txt
└── .env.example
```

---

## Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/customer-support-agent.git
cd customer-support-agent
```

### 2. Create a virtual environment

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env
# Edit .env and add your Groq API key
```

### 5. Run the Streamlit app

```bash
streamlit run app.py
```

The app opens at `http://localhost:8501`.

---

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `GROQ_API_KEY` | ✅ Yes | — | Free key from [console.groq.com/keys](https://console.groq.com/keys) |
| `GROQ_MODEL` | ❌ No | `llama-3.3-70b-versatile` | Model to use (see options below) |

**Available models:**

| Model | Speed | Quality | Free Tier |
|-------|-------|---------|-----------|
| `llama-3.3-70b-versatile` | Medium | Best | 14,400 req/day |
| `openai/gpt-oss-20b` | Fast | Good | 14,400 req/day |
| `llama-3.1-8b-instant` | Fastest | Good | Higher daily limit |

---

## Structured Output Schemas

```python
class ClassificationOutput(BaseModel):
    category: Literal["FAQ", "Billing", "Technical", "Account", "Refund", "Complaint", "Other"]
    confidence: float      # 0.0 – 1.0
    complexity: Literal["low", "medium", "high"]
    sentiment: Literal["positive", "neutral", "frustrated", "angry"]

class SupportResponse(BaseModel):
    answer: str
    resolved: bool
    escalation_required: bool
    escalation_reason: str

class QualityCheckOutput(BaseModel):
    is_adequate: bool
    score: int             # 0 – 100
    improvement_hint: str
```

---

## Human Escalation Logic

Auto-escalation triggers (no LLM needed):
- `sentiment == "angry"` → immediate escalation
- `confidence < 0.6` → uncertain routing
- `retry_count >= 3` → repeated quality failures
- `escalation_required` set by billing/technical node

Escalation output:
```json
{
  "escalation_required": true,
  "ticket_id": "TICKET-2026-0001",
  "department": "Billing & Payments",
  "priority": "High",
  "reason": "Angry customer with unresolved billing dispute"
}
```

---

## Demo Examples

### FAQ Resolution
> **Query:** "How do I reset my password?"
> **Route:** FAQ → faq_resolver → response_generator → quality_checker → END
> **Result:** ✓ Resolved immediately with step-by-step instructions

### Billing Escalation
> **Query:** "I was charged twice and I'm furious! Give me my money back NOW!"
> **Route:** Billing → billing_support → response_generator → quality_checker → escalation_decision → human_escalation
> **Result:** 🎫 TICKET-2026-0001 generated, escalated to Billing & Payments (High priority)

### Technical Support with Retry
> **Query:** "The API keeps returning 503 errors on all my requests"
> **Route:** Technical → technical_support → response_generator → quality_checker (retry if needed) → END
> **Result:** Step-by-step troubleshooting guide with fallback to escalation

---

## Graph Visualization

The graph image is auto-generated at startup:

```python
graph.get_graph().draw_mermaid_png(output_file_path="flowchart/support_graph.png")
```

See [`flowchart/support_graph.png`](flowchart/support_graph.png) for the visual workflow.

---

## Quality Requirements Checklist

- [x] Runs without errors
- [x] LangGraph best practices (StateGraph, TypedDict, MemorySaver)
- [x] Clear node separation (9 nodes across 5 files)
- [x] Conditional routing (3 conditional edges)
- [x] Retry loop (quality_checker → response_generator, max 3)
- [x] Tool use (4 tools: FAQ, policy, search, ticket)
- [x] Memory (MemorySaver + thread_id)
- [x] Structured outputs (3 Pydantic schemas with `with_structured_output`)
- [x] Presentation-ready Streamlit UI
- [x] GitHub-ready structure
- [x] University LangGraph assignment compliant

---

## License

MIT License — see [LICENSE](LICENSE).
