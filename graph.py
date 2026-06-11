"""Customer Support Agent — LangGraph graph assembly.

Workflow type: CONDITIONAL WORKFLOW (assignment requirement 3).

Graph structure:
  START
    → classify_request      (classify query into category/sentiment/complexity)
    → analyze_complexity    (record classification into history)
    → [category_router]     (conditional edge — requirement 4)
        ├── FAQ       → faq_resolver
        ├── Billing   → billing_support
        ├── Technical → technical_support
        ├── Account   → billing_support   (account queries use billing/policy tooling)
        ├── Refund    → billing_support   (refunds use billing tooling)
        ├── Complaint → escalation_decision (complaints go straight to escalation check)
        └── Other     → technical_support
    → response_generator    (assemble final response — all paths merge here)
    → quality_checker       (evaluate quality)
    → [quality_router]      (conditional edge — RETRY LOOP, requirement 3)
        ├── retry (retry_count < 3, score low) → response_generator
        └── pass  (adequate or max retries)   → escalation_decision
    → escalation_decision   (decide if human intervention needed)
    → [escalation_router]   (conditional edge)
        ├── escalate → human_escalation → END
        └── done     → END

Persistence via MemorySaver + thread_id (assignment requirement 6).
"""
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

from state import SupportState
from nodes import (
    classify_request,
    analyze_complexity,
    faq_resolver,
    response_generator,
    billing_support,
    technical_support,
    escalation_decision,
    human_escalation,
    quality_checker,
)

# Tuning knobs (kept consistent with original project style)
MAX_RETRIES = 3        # maximum quality-check retries before forced escalation
QUALITY_THRESHOLD = 70  # minimum acceptable quality score (0-100)


# ---------------------------------------------------------------------------
# Conditional edge functions (assignment requirement 4)
# ---------------------------------------------------------------------------

def route_by_category(state: SupportState) -> str:
    """Conditional edge: route to the appropriate support node based on category."""
    category = state.get("category", "Other")
    routing = {
        "FAQ":       "faq_resolver",
        "Billing":   "billing_support",
        "Technical": "technical_support",
        "Account":   "billing_support",   # account queries use policy tooling
        "Refund":    "billing_support",   # refunds use billing/policy tooling
        "Complaint": "escalation_decision",  # complaints → direct escalation check
        "Other":     "technical_support",
    }
    return routing.get(category, "technical_support")


def route_after_faq(state: SupportState) -> str:
    """Conditional edge after faq_resolver: if FAQ hit, go to quality check; else response_generator."""
    # If faq_resolver found a match it sets answer; if not, response_generator handles it
    answer = state.get("answer", "")
    status = state.get("status", "")
    if status == "faq_resolved" and answer:
        return "quality_checker"
    return "response_generator"


def route_after_quality(state: SupportState) -> str:
    """Conditional edge: retry loop — loop back on low quality, else proceed.

    This implements the assignment loop requirement (requirement 3):
      quality_checker
        ↓ low score + retry_count < MAX_RETRIES → response_generator (loop)
        ↓ adequate OR retry_count >= MAX_RETRIES → escalation_decision
    """
    status = state.get("status", "")
    retry_count = state.get("retry_count", 0)

    if status.startswith("quality_retry") and retry_count < MAX_RETRIES:
        return "retry"
    return "pass"


def route_after_escalation(state: SupportState) -> str:
    """Conditional edge: escalate to human agent or finish."""
    if state.get("escalation_required", False):
        return "escalate"
    return "done"


# ---------------------------------------------------------------------------
# Graph builder
# ---------------------------------------------------------------------------

def build_graph(checkpointer=None):
    """Construct and compile the Customer Support Agent StateGraph."""
    workflow = StateGraph(SupportState)

    # --- Register all nodes ---
    workflow.add_node("classify_request", classify_request)
    workflow.add_node("analyze_complexity", analyze_complexity)
    workflow.add_node("faq_resolver", faq_resolver)
    workflow.add_node("billing_support", billing_support)
    workflow.add_node("technical_support", technical_support)
    workflow.add_node("response_generator", response_generator)
    workflow.add_node("quality_checker", quality_checker)
    workflow.add_node("escalation_decision", escalation_decision)
    workflow.add_node("human_escalation", human_escalation)

    # --- Sequential backbone ---
    workflow.add_edge(START, "classify_request")
    workflow.add_edge("classify_request", "analyze_complexity")

    # --- Category routing (conditional — assignment requirement 4) ---
    workflow.add_conditional_edges(
        "analyze_complexity",
        route_by_category,
        {
            "faq_resolver":        "faq_resolver",
            "billing_support":     "billing_support",
            "technical_support":   "technical_support",
            "escalation_decision": "escalation_decision",
        },
    )

    # --- Post-FAQ conditional: FAQ hit → quality check; miss → response gen ---
    workflow.add_conditional_edges(
        "faq_resolver",
        route_after_faq,
        {
            "quality_checker":    "quality_checker",
            "response_generator": "response_generator",
        },
    )

    # --- Support nodes all merge into response_generator ---
    workflow.add_edge("billing_support", "response_generator")
    workflow.add_edge("technical_support", "response_generator")

    # --- Retry loop (conditional — assignment requirement 3) ---
    workflow.add_edge("response_generator", "quality_checker")
    workflow.add_conditional_edges(
        "quality_checker",
        route_after_quality,
        {
            "retry": "response_generator",       # loop back
            "pass":  "escalation_decision",      # proceed
        },
    )

    # --- Escalation routing ---
    workflow.add_conditional_edges(
        "escalation_decision",
        route_after_escalation,
        {
            "escalate": "human_escalation",
            "done":     END,
        },
    )

    workflow.add_edge("human_escalation", END)

    return workflow.compile(checkpointer=checkpointer or MemorySaver())


# Convenience singleton for quick imports / notebook use
graph = build_graph()
