"""Customer Support Agent — Streamlit dashboard (assignment requirement 8).

Run with:  streamlit run app.py

The compiled graph is cached with @st.cache_resource so its in-memory MemorySaver
checkpoint survives Streamlit reruns; the active thread_id lives in session_state.

Phase state-machine:
  idle  → submitting a query kicks off graph streaming
  done  → graph has finished (resolved or escalated)
The UI re-renders from conversation_history stored in the graph checkpoint.
"""
import os
import uuid

import streamlit as st
from dotenv import load_dotenv

import ui
from graph import build_graph

load_dotenv()

st.set_page_config(
    page_title="SupportAI — Customer Support Agent",
    page_icon="🤝",
    layout="wide",
)
st.markdown(ui.inject_css(), unsafe_allow_html=True)

EXAMPLE_QUERIES = [
    "How do I reset my password?",
    "I was charged twice this month, please help!",
    "The app keeps crashing on my iPhone — I'm very frustrated!",
    "What is your refund policy for annual plans?",
    "I need to cancel my subscription immediately.",
    "How do I export my data in CSV format?",
]


# ---------------------------------------------------------------------------
# Cached graph + session helpers
# ---------------------------------------------------------------------------
@st.cache_resource
def get_graph():
    """Build the graph once; its MemorySaver persists across reruns."""
    return build_graph()


def _init_state():
    ss = st.session_state
    ss.setdefault("thread_id", str(uuid.uuid4()))
    ss.setdefault("phase", "idle")       # idle | done
    ss.setdefault("error", "")
    ss.setdefault("query_input", "")
    ss.setdefault("stats_total", 0)
    ss.setdefault("stats_resolved", 0)
    ss.setdefault("stats_escalated", 0)


def _config():
    return {"configurable": {"thread_id": st.session_state.thread_id}}


def _reset_session():
    st.session_state.thread_id = str(uuid.uuid4())
    st.session_state.phase = "idle"
    st.session_state.error = ""
    st.session_state.query_input = ""
    # Note: stats persist intentionally across conversations


def _get_state_values() -> dict:
    """Get current graph state values, or empty dict if none."""
    try:
        snap = get_graph().get_state(_config())
        return snap.values if snap else {}
    except Exception:
        return {}


# ---------------------------------------------------------------------------
# Graph streaming
# ---------------------------------------------------------------------------
def _stream(user_query: str):
    """Stream the graph for a new user query and update session state."""
    graph = get_graph()
    st.session_state.error = ""

    # Map graph node names to the stepper's "support_node" slot
    SUPPORT_SLOT_NODES = {"faq_resolver", "billing_support", "technical_support"}

    with st.container(border=True):
        st.markdown(ui.section("Processing your request", "⚙️"), unsafe_allow_html=True)
        track = st.empty()
        caption = st.empty()
        done_nodes: set = set()
        track.markdown(ui.stepper(done_nodes, "classify_request"), unsafe_allow_html=True)

        try:
            for chunk in graph.stream(
                {"user_query": user_query, "retry_count": 0, "conversation_history": [
                    {"role": "user", "content": user_query, "metadata": {"type": "user_query"}}
                ]},
                _config(),
                stream_mode="updates",
            ):
                for node, _update in chunk.items():
                    if node == "__interrupt__":
                        continue
                    done_nodes.add(node)
                    # Map support nodes to the stepper slot
                    display_node = "support_node" if node in SUPPORT_SLOT_NODES else node
                    nxt = ui.NEXT.get(display_node)
                    track.markdown(ui.stepper(done_nodes, nxt), unsafe_allow_html=True)
                    caption.caption(f"✓ {node.replace('_', ' ').title()} complete")

            st.session_state.phase = "done"

            # Update session stats
            vals = _get_state_values()
            st.session_state.stats_total += 1
            if vals.get("resolved"):
                st.session_state.stats_resolved += 1
            if vals.get("escalation_required"):
                st.session_state.stats_escalated += 1

        except Exception as exc:
            msg = str(exc)
            low = msg.lower()
            if "rate_limit" in low or "429" in low or "tokens per day" in low:
                st.session_state.error = (
                    "RATE_LIMIT::Groq's free-tier token limit was hit. "
                    "Switch to **llama-3.1-8b-instant** in the sidebar, or wait for the quota to reset.\n\n"
                    f"Details: {msg}"
                )
            elif "api_key" in low or "no groq" in low:
                st.session_state.error = "API_KEY::No Groq API key found. Add your key in the sidebar."
            else:
                st.session_state.error = msg

    st.rerun()


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
def sidebar():
    with st.sidebar:
        st.markdown('<div class="cs-side-title">🤝 SupportAI</div>', unsafe_allow_html=True)
        st.write("")

        key = st.text_input(
            "Groq API key",
            value=os.getenv("GROQ_API_KEY", ""),
            type="password",
            help="Free key at console.groq.com/keys. Used only for this session.",
        )
        if key:
            os.environ["GROQ_API_KEY"] = key.strip()

        model = st.selectbox(
            "Model",
            ["llama-3.3-70b-versatile", "openai/gpt-oss-20b", "llama-3.1-8b-instant"],
            index=0,
            help=(
                "70B gives best classification accuracy. "
                "8b-instant is fastest but has tighter per-minute limits."
            ),
        )
        os.environ["GROQ_MODEL"] = model

        st.divider()

        # Thread info
        st.markdown("**Session**")
        st.code(f"Thread: {st.session_state.thread_id[:8]}...", language=None)
        st.caption("Workflow: Conditional + Retry Loop")

        st.divider()

        # Agent stats
        st.markdown("**Agent Statistics**")
        st.markdown(
            ui.stats_panel(
                st.session_state.stats_total,
                st.session_state.stats_resolved,
                st.session_state.stats_escalated,
            ),
            unsafe_allow_html=True,
        )

        st.write("")
        if st.button("🔄 New Conversation", use_container_width=True):
            _reset_session()
            st.rerun()

        st.divider()
        st.markdown(
            "**Graph Nodes**\n\n"
            "`classify_request` → `analyze_complexity`\n\n"
            "→ `faq_resolver` | `billing_support` | `technical_support`\n\n"
            "→ `response_generator` → `quality_checker`\n\n"
            "→ `escalation_decision` → `human_escalation`"
        )
        st.caption("Conditional routing + quality retry loop (max 3)")

        return key


# ---------------------------------------------------------------------------
# Render conversation history
# ---------------------------------------------------------------------------
def render_conversation(vals: dict):
    """Render all messages from the conversation history stored in state."""
    history = vals.get("conversation_history", [])
    if not history:
        return

    chat_html_parts = []
    for msg in history:
        role = msg.get("role", "assistant")
        content = msg.get("content", "")
        metadata = msg.get("metadata", {})
        if content:
            chat_html_parts.append(ui.chat_bubble(role, content, metadata))

    if chat_html_parts:
        st.markdown(
            f'<div class="cs-chat">{"".join(chat_html_parts)}</div>',
            unsafe_allow_html=True,
        )


def render_metadata_badges(vals: dict):
    """Render category / sentiment / complexity badges for the current state."""
    category = vals.get("category")
    sentiment = vals.get("sentiment")
    complexity = vals.get("complexity")

    if not any([category, sentiment, complexity]):
        return

    badges = []
    if category:
        badges.append(ui.category_badge(category))
    if sentiment:
        badges.append(ui.sentiment_badge(sentiment))
    if complexity:
        badges.append(ui.complexity_badge(complexity))

    confidence = vals.get("confidence")
    if confidence is not None:
        col = "#059669" if confidence >= 0.8 else "#d97706" if confidence >= 0.6 else "#dc2626"
        badges.append(
            f'<span class="cs-badge" style="background:#f3f4f6;color:{col};'
            f'font-size:.85rem;padding:.35rem .75rem;">'
            f'📊 {confidence:.0%} confidence</span>'
        )

    st.markdown(f'<div class="cs-badges">{"".join(badges)}</div>', unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Phase: idle
# ---------------------------------------------------------------------------
def phase_idle(key: str):
    st.markdown(ui.hero(), unsafe_allow_html=True)

    with st.container(border=True):
        query = st.chat_input(
            "Describe your issue or question…",
            key="chat_input_idle",
        )
        if query and query.strip():
            if not key:
                st.warning("Add your Groq API key in the sidebar to begin.", icon="🔑")
            else:
                _stream(query.strip())

        if not key:
            st.info("Add your Groq API key in the sidebar to begin.", icon="🔑")

        st.caption("Try an example:")
        cols = st.columns(3)
        for i, (col, ex) in enumerate(zip(cols * 2, EXAMPLE_QUERIES)):
            if col.button(ex, use_container_width=True, key=f"ex_{i}"):
                if not key:
                    st.warning("Add your Groq API key in the sidebar first.", icon="🔑")
                else:
                    _stream(ex)


# ---------------------------------------------------------------------------
# Phase: done
# ---------------------------------------------------------------------------
def phase_done(key: str):
    vals = _get_state_values()

    st.markdown(ui.stepper(set(k for k, _, _ in ui.STEPS)), unsafe_allow_html=True)
    st.write("")

    # Metadata badges row
    render_metadata_badges(vals)
    st.write("")

    # Escalation card (if escalated)
    ticket_id = vals.get("ticket_id")
    if ticket_id and vals.get("escalation_required"):
        # Extract department and priority from conversation history
        department = "Human Support"
        priority = "Medium"
        reason = vals.get("escalation_reason", "Escalated for human review.")
        for msg in (vals.get("conversation_history") or []):
            meta = msg.get("metadata", {})
            if meta.get("type") == "escalation":
                department = meta.get("department", department)
                priority = meta.get("priority", priority)
                break
        st.markdown(
            ui.escalation_card(ticket_id, department, priority, reason),
            unsafe_allow_html=True,
        )

    # Resolution status
    resolved = vals.get("resolved", False)
    status_label = "✓ Issue Resolved" if resolved else ("🎫 Escalated to Human Agent" if ticket_id else "⏳ Awaiting Resolution")
    status_cls = "yes" if resolved else "no"
    st.markdown(
        f'<span class="cs-resolved {status_cls}">{status_label}</span>',
        unsafe_allow_html=True,
    )
    st.write("")

    # Conversation
    st.markdown(ui.section("Conversation", "💬"), unsafe_allow_html=True)
    with st.container(border=True):
        render_conversation(vals)

    st.write("")

    # Follow-up query
    with st.container(border=True):
        st.markdown(ui.section("Ask a follow-up", "✍️"), unsafe_allow_html=True)
        follow_up = st.chat_input("Ask another question…", key="chat_input_done")
        if follow_up and follow_up.strip():
            if not key:
                st.warning("Add your Groq API key in the sidebar.", icon="🔑")
            else:
                # Start a fresh conversation thread for each query
                _reset_session()
                _stream(follow_up.strip())

        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔄 New Conversation", use_container_width=True):
                _reset_session()
                st.rerun()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    _init_state()
    key = sidebar()

    st.markdown(ui.topbar(), unsafe_allow_html=True)

    # Error display (preserves original error handling pattern)
    if st.session_state.error:
        err = st.session_state.error
        if err.startswith("RATE_LIMIT::"):
            st.warning(err.replace("RATE_LIMIT::", ""), icon="⏳")
        elif err.startswith("API_KEY::"):
            st.error(err.replace("API_KEY::", ""), icon="🔑")
        else:
            st.error(f"Something went wrong: {err}", icon="⚠️")

    phase = st.session_state.phase
    if phase == "idle":
        phase_idle(key)
    elif phase == "done":
        phase_done(key)

    st.markdown(ui.footer(), unsafe_allow_html=True)


if __name__ == "__main__":
    main()
