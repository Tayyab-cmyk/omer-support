"""Shared graph state for the Customer Support Agent (assignment requirement 1: TypedDict + reducer).

`conversation_history` uses an `operator.add` reducer so each turn appends its
message dict to the list instead of overwriting it. All other keys use the
default last-write-wins behaviour.

Structured outputs (classification / response) are stored as plain dicts
(`model.model_dump()`) so the state stays JSON-serializable for the MemorySaver
checkpoint and the Streamlit session.
"""
import operator
from typing import TypedDict, List, Annotated


class SupportState(TypedDict, total=False):
    # Input
    user_query: str

    # Classification outputs (set by classify_request)
    category: str           # FAQ | Billing | Technical | Account | Refund | Complaint | Other
    confidence: float       # 0.0 – 1.0 from ClassificationOutput
    complexity: str         # low | medium | high
    sentiment: str          # positive | neutral | frustrated | angry

    # Resolution outputs (set by support nodes + response_generator)
    answer: str
    resolved: bool
    escalation_required: bool
    escalation_reason: str

    # Retry loop counter (set by draft / quality nodes)
    retry_count: int

    # Ticket (set by human_escalation)
    ticket_id: str

    # Scratch pad for tool call results
    tool_outputs: dict      # keyed by tool name, value is raw tool output

    # Appended each turn by response_generator / human_escalation
    conversation_history: Annotated[List[dict], operator.add]

    # Human-readable stage label for the UI
    status: str

    # Persisted across Streamlit reruns via MemorySaver
    thread_id: str
