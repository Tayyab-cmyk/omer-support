"""Presentation layer for the Customer Support Agent — CSS theme + HTML components.

Keeps app.py focused on flow/state while this module owns the look & feel.
Extends the original Blogerr design system with support-themed components.
All components return HTML strings rendered with st.markdown(unsafe_allow_html=True).
"""
import html as html_lib

# Pipeline steps for the stepper: (state-key, label, icon)
STEPS = [
    ("classify_request",    "Classify",   "🔍"),
    ("analyze_complexity",  "Analyze",    "🧠"),
    ("support_node",        "Support",    "🛠️"),
    ("response_generator",  "Response",   "✍️"),
    ("quality_checker",     "Quality",    "✅"),
    ("escalation_decision", "Escalate?",  "⚖️"),
    ("human_escalation",    "Human",      "👤"),
]
NEXT = {k: STEPS[i + 1][0] for i, (k, _, _) in enumerate(STEPS[:-1])}

# Map actual node names to the stepper's "support_node" slot
SUPPORT_NODES = {"faq_resolver", "billing_support", "technical_support"}

# Category colors and icons
CATEGORY_CONFIG = {
    "FAQ":       {"color": "#6d5efc", "bg": "#efecff", "icon": "❓"},
    "Billing":   {"color": "#0ea5e9", "bg": "#e0f2fe", "icon": "💳"},
    "Technical": {"color": "#8b5cf6", "bg": "#f3e8ff", "icon": "🔧"},
    "Account":   {"color": "#10b981", "bg": "#d1fae5", "icon": "👤"},
    "Refund":    {"color": "#f59e0b", "bg": "#fef3c7", "icon": "💰"},
    "Complaint": {"color": "#ef4444", "bg": "#fce7f3", "icon": "⚠️"},
    "Other":     {"color": "#6b7280", "bg": "#f3f4f6", "icon": "📋"},
}

SENTIMENT_CONFIG = {
    "positive":   {"color": "#059669", "bg": "#d1fae5", "icon": "😊"},
    "neutral":    {"color": "#6b7280", "bg": "#f3f4f6", "icon": "😐"},
    "frustrated": {"color": "#d97706", "bg": "#fef3c7", "icon": "😤"},
    "angry":      {"color": "#dc2626", "bg": "#fee2e2", "icon": "😠"},
}

COMPLEXITY_CONFIG = {
    "low":    {"color": "#059669", "label": "Low"},
    "medium": {"color": "#d97706", "label": "Medium"},
    "high":   {"color": "#dc2626", "label": "High"},
}


def inject_css() -> str:
    return """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root {
  --cs-primary:#6d5efc; --cs-primary2:#9b8bff; --cs-ink:#1b1f2a;
  --cs-muted:#6b7280; --cs-line:#e9eaf3; --cs-bg:#f5f6fb; --cs-card:#ffffff;
  --cs-good:#16a34a; --cs-ok:#d97706; --cs-bad:#dc2626;
  --cs-shadow:0 10px 30px -12px rgba(40,33,120,.22);
  --cs-shadow-sm:0 2px 12px -4px rgba(40,33,120,.12);
}

html, body, [class*="css"], .stApp { font-family:'Inter',system-ui,sans-serif; }
.stApp {
   background:
      radial-gradient(1200px 500px at 10% -10%, #ece9ff 0%, rgba(236,233,255,0) 55%),
      radial-gradient(1000px 500px at 110% 0%, #e6f0ff 0%, rgba(230,240,255,0) 50%),
      var(--cs-bg);
}

/* hide default chrome */
#MainMenu, [data-testid="stToolbar"], footer { visibility:hidden; height:0; }
header[data-testid="stHeader"] { background:transparent; }
.block-container { padding-top:1.6rem; padding-bottom:4rem; max-width:1120px; }

/* ---- top brand bar ---- */
.cs-topbar { display:flex; align-items:center; justify-content:space-between; margin-bottom:1.2rem; }
.cs-brand { display:flex; align-items:center; gap:.6rem; font-weight:800; font-size:1.15rem; color:var(--cs-ink); font-family:'Plus Jakarta Sans',sans-serif; }
.cs-logo { width:36px; height:36px; border-radius:11px; display:grid; place-items:center;
  background:linear-gradient(135deg,var(--cs-primary),var(--cs-primary2)); color:#fff; font-size:1.15rem;
  box-shadow:var(--cs-shadow); }
.cs-tag { font-size:.72rem; font-weight:600; color:var(--cs-primary); background:#efecff;
  padding:.28rem .6rem; border-radius:999px; border:1px solid #e0dbff; }

/* ---- hero ---- */
.cs-hero { text-align:center; padding:1.6rem 0 .8rem; }
.cs-hero h1 { font-family:'Plus Jakarta Sans',sans-serif; font-weight:800; font-size:2.8rem;
  line-height:1.08; margin:0 0 .6rem; color:var(--cs-ink); letter-spacing:-.025em; }
.cs-hero h1 .grad { background:linear-gradient(120deg,var(--cs-primary),#b06bff 60%,#5b8def);
  -webkit-background-clip:text; background-clip:text; -webkit-text-fill-color:transparent; }
.cs-hero p { color:var(--cs-muted); font-size:1.05rem; max-width:540px; margin:0 auto; }
.cs-chips { display:flex; gap:.5rem; justify-content:center; flex-wrap:wrap; margin:1rem 0 .2rem; }
.cs-chip { font-size:.78rem; color:#444; background:#fff; border:1px solid var(--cs-line);
  padding:.4rem .75rem; border-radius:999px; box-shadow:var(--cs-shadow-sm); }
.cs-chip b { color:var(--cs-primary); }

/* ---- cards ---- */
div[data-testid="stVerticalBlockBorderWrapper"] {
  background:var(--cs-card); border:1px solid var(--cs-line)!important; border-radius:18px!important;
  box-shadow:var(--cs-shadow); padding:.4rem .25rem; }

/* ---- section heading ---- */
.cs-sec { display:flex; align-items:center; gap:.55rem; font-weight:700; font-size:1.1rem;
  color:var(--cs-ink); margin:.2rem 0 .9rem; }
.cs-sec .cs-ico { width:30px;height:30px;border-radius:9px;display:grid;place-items:center;
  background:#efecff; font-size:1rem; }

/* ---- stepper ---- */
.cs-stepper { display:flex; align-items:flex-start; justify-content:space-between; margin:.4rem .2rem 0; }
.cs-step { display:flex; flex-direction:column; align-items:center; gap:.4rem; min-width:56px; text-align:center; }
.cs-dot { width:42px; height:42px; border-radius:50%; display:grid; place-items:center; font-size:1rem;
  background:#fff; border:2px solid var(--cs-line); color:var(--cs-muted); transition:all .25s; }
.cs-step .cs-tx { font-size:.68rem; font-weight:600; color:var(--cs-muted); }
.cs-step.done .cs-dot { background:linear-gradient(135deg,var(--cs-primary),var(--cs-primary2));
  border-color:transparent; color:#fff; box-shadow:0 6px 16px -6px rgba(109,94,252,.6); }
.cs-step.done .cs-tx { color:var(--cs-ink); }
.cs-step.active .cs-dot { border-color:var(--cs-primary); color:var(--cs-primary);
  animation:cs-pulse 1.2s infinite; }
.cs-step.active .cs-tx { color:var(--cs-primary); font-weight:700; }
.cs-conn { flex:1; height:3px; border-radius:3px; background:var(--cs-line); margin-top:20px; }
.cs-conn.done { background:linear-gradient(90deg,var(--cs-primary),var(--cs-primary2)); }
@keyframes cs-pulse { 0%{box-shadow:0 0 0 0 rgba(109,94,252,.4);} 70%{box-shadow:0 0 0 8px rgba(109,94,252,0);} 100%{box-shadow:0 0 0 0 rgba(109,94,252,0);} }

/* ---- chat bubbles ---- */
.cs-chat { display:flex; flex-direction:column; gap:1rem; padding:.5rem 0; }
.cs-msg { display:flex; gap:.75rem; align-items:flex-start; }
.cs-msg.user { flex-direction:row-reverse; }
.cs-avatar { width:36px; height:36px; border-radius:50%; display:grid; place-items:center;
  font-size:1rem; flex-shrink:0; }
.cs-avatar.user-av { background:linear-gradient(135deg,var(--cs-primary),var(--cs-primary2)); color:#fff; }
.cs-avatar.bot-av { background:#f0f0f7; border:1px solid var(--cs-line); }
.cs-bubble { max-width:75%; padding:.9rem 1.2rem; border-radius:18px; font-size:.93rem;
  line-height:1.55; box-shadow:var(--cs-shadow-sm); }
.cs-bubble.user { background:linear-gradient(135deg,var(--cs-primary),var(--cs-primary2));
  color:#fff; border-bottom-right-radius:4px; }
.cs-bubble.bot { background:#fff; border:1px solid var(--cs-line); color:var(--cs-ink);
  border-bottom-left-radius:4px; }
.cs-bubble.escalation { background:linear-gradient(135deg,#fef2f2,#fce7f3);
  border:1px solid #fecaca; border-bottom-left-radius:4px; color:#7f1d1d; }
.cs-bubble.system { background:#f8f7ff; border:1px solid #e8e5ff;
  border-radius:10px; color:var(--cs-muted); font-size:.82rem; font-style:italic;
  max-width:100%; padding:.6rem 1rem; }

/* ---- metadata badges ---- */
.cs-badges { display:flex; gap:.4rem; flex-wrap:wrap; margin-top:.5rem; }
.cs-badge { display:inline-flex; align-items:center; gap:.3rem; font-size:.72rem; font-weight:600;
  padding:.25rem .55rem; border-radius:999px; }

/* ---- escalation card ---- */
.cs-ticket { background:linear-gradient(135deg,#fef2f2,#fff7ed);
  border:1.5px solid #fecaca; border-radius:16px; padding:1.2rem 1.4rem;
  margin:.5rem 0; }
.cs-ticket .t-id { font-family:'Plus Jakarta Sans',sans-serif; font-size:1.4rem;
  font-weight:800; color:#991b1b; letter-spacing:.02em; }
.cs-ticket .t-meta { font-size:.82rem; color:#7f1d1d; margin-top:.3rem; }
.cs-ticket .t-row { display:flex; gap:1.5rem; margin-top:.6rem; flex-wrap:wrap; }
.cs-ticket .t-item { font-size:.8rem; }
.cs-ticket .t-item .lbl { color:var(--cs-muted); font-weight:500; }
.cs-ticket .t-item .val { font-weight:700; color:var(--cs-ink); }

/* ---- stat metrics ---- */
.cs-stats { display:grid; grid-template-columns:repeat(3,1fr); gap:.6rem; }
.cs-stat { background:#fff; border:1px solid var(--cs-line); border-radius:12px;
  padding:.75rem .9rem; }
.cs-stat .sv { font-size:1.4rem; font-weight:800; color:var(--cs-ink); line-height:1; }
.cs-stat .sl { font-size:.7rem; font-weight:600; color:var(--cs-muted); margin-top:.3rem;
  text-transform:uppercase; letter-spacing:.05em; }
.cs-stat .sv.good{color:var(--cs-good);} .cs-stat .sv.ok{color:var(--cs-ok);} .cs-stat .sv.bad{color:var(--cs-bad);}

/* ---- buttons ---- */
.stButton>button, .stDownloadButton>button, .stFormSubmitButton>button {
  border-radius:11px; font-weight:600; border:1px solid var(--cs-line); padding:.55rem 1rem;
  transition:transform .12s ease, box-shadow .2s ease; font-family:'Inter',sans-serif; }
.stButton>button:hover, .stDownloadButton>button:hover { transform:translateY(-1px); }
.stButton>button[kind="primary"] {
  background:linear-gradient(135deg,var(--cs-primary),var(--cs-primary2)); color:#fff; border:none;
  box-shadow:0 10px 22px -10px rgba(109,94,252,.7); }
.stButton>button[kind="primary"]:hover { box-shadow:0 14px 26px -10px rgba(109,94,252,.85); }

/* ---- inputs ---- */
.stTextInput>div>div>input, .stTextArea textarea, .stChatInput textarea {
  border-radius:11px!important; border:1px solid var(--cs-line)!important;
  font-family:'Inter',sans-serif!important; }
.stTextInput>div>div>input:focus, .stTextArea textarea:focus {
  border-color:var(--cs-primary)!important; box-shadow:0 0 0 3px rgba(109,94,252,.15)!important; }

/* chat input */
.stChatInput { border-radius:14px!important; }

/* sidebar */
section[data-testid="stSidebar"] { background:#ffffffcc; backdrop-filter:blur(6px); border-right:1px solid var(--cs-line); }
.cs-side-title { font-weight:800; font-size:1.05rem; font-family:'Plus Jakarta Sans',sans-serif; }

/* footer */
.cs-foot { text-align:center; color:#9aa0ad; font-size:.78rem; margin-top:2rem; }

/* resolved / unresolved pill */
.cs-resolved { display:inline-flex; align-items:center; gap:.35rem; font-size:.8rem; font-weight:700;
  padding:.35rem .75rem; border-radius:999px; }
.cs-resolved.yes { background:#d1fae5; color:#065f46; }
.cs-resolved.no  { background:#fee2e2; color:#991b1b; }
</style>
"""


def topbar() -> str:
    return """
<div class="cs-topbar">
  <div class="cs-brand"><span class="cs-logo">🤝</span> SupportAI</div>
  <span class="cs-tag">⚡ Groq · LangGraph · Conditional Workflow</span>
</div>
"""


def hero() -> str:
    return """
<div class="cs-hero">
  <h1>AI-Powered<br><span class="grad">Customer Support</span></h1>
  <p>Intelligent support agent that classifies requests, resolves issues automatically,
     and escalates complex cases to human agents with a ticket ID.</p>
  <div class="cs-chips">
    <div class="cs-chip">🔍 <b>Smart Classification</b></div>
    <div class="cs-chip">🛠️ <b>Multi-Category Support</b></div>
    <div class="cs-chip">🔁 <b>Quality Retry Loop</b></div>
    <div class="cs-chip">👤 <b>Human Escalation</b></div>
  </div>
</div>
"""


def section(title: str, icon: str = "•") -> str:
    return f'<div class="cs-sec"><span class="cs-ico">{icon}</span>{html_lib.escape(title)}</div>'


def stepper(done: set, active: str | None = None) -> str:
    """Render the pipeline stepper. Maps support_nodes to the 'support_node' slot."""
    # Normalize: map actual node names to stepper slots
    normalized_done = set()
    for d in done:
        if d in SUPPORT_NODES:
            normalized_done.add("support_node")
        else:
            normalized_done.add(d)

    if active in SUPPORT_NODES:
        active = "support_node"

    parts = []
    for i, (key, label, icon) in enumerate(STEPS):
        if key in normalized_done:
            cls, mark = "done", "✓"
        elif key == active:
            cls, mark = "active", icon
        else:
            cls, mark = "", icon
        parts.append(
            f'<div class="cs-step {cls}"><div class="cs-dot">{mark}</div>'
            f'<div class="cs-tx">{label}</div></div>'
        )
        if i < len(STEPS) - 1:
            parts.append(f'<div class="cs-conn {"done" if key in normalized_done else ""}"></div>')
    return f'<div class="cs-stepper">{"".join(parts)}</div>'


def chat_bubble(role: str, content: str, metadata: dict | None = None) -> str:
    """Render a single chat message bubble."""
    meta = metadata or {}
    msg_type = meta.get("type", "")

    if role == "user":
        esc_content = html_lib.escape(content).replace("\n", "<br>")
        return (
            f'<div class="cs-msg user">'
            f'<div class="cs-avatar user-av">👤</div>'
            f'<div class="cs-bubble user">{esc_content}</div>'
            f'</div>'
        )
    elif role == "system":
        esc_content = content  # system messages may contain markdown-style markup
        return (
            f'<div class="cs-msg">'
            f'<div class="cs-bubble system">{esc_content}</div>'
            f'</div>'
        )
    else:
        # assistant
        bubble_cls = "escalation" if msg_type == "escalation" else "bot"
        avatar = "🚨" if msg_type == "escalation" else "🤖"
        # Render content preserving newlines
        esc_content = html_lib.escape(content).replace("\n", "<br>")
        badges_html = ""
        if meta.get("category"):
            cfg = CATEGORY_CONFIG.get(meta["category"], CATEGORY_CONFIG["Other"])
            badges_html += (
                f'<span class="cs-badge" style="background:{cfg["bg"]};color:{cfg["color"]}">'
                f'{cfg["icon"]} {meta["category"]}</span>'
            )
        if meta.get("resolved") is not None:
            r = meta["resolved"]
            badges_html += (
                f'<span class="cs-resolved {"yes" if r else "no"}">'
                f'{"✓ Resolved" if r else "⏳ Escalated"}</span>'
            )

        badges_block = f'<div class="cs-badges">{badges_html}</div>' if badges_html else ""

        return (
            f'<div class="cs-msg">'
            f'<div class="cs-avatar bot-av">{avatar}</div>'
            f'<div>'
            f'<div class="cs-bubble {bubble_cls}">{esc_content}</div>'
            f'{badges_block}'
            f'</div>'
            f'</div>'
        )


def category_badge(category: str) -> str:
    cfg = CATEGORY_CONFIG.get(category, CATEGORY_CONFIG["Other"])
    return (
        f'<span class="cs-badge" '
        f'style="background:{cfg["bg"]};color:{cfg["color"]};font-size:.85rem;padding:.35rem .75rem;">'
        f'{cfg["icon"]} {html_lib.escape(category)}</span>'
    )


def sentiment_badge(sentiment: str) -> str:
    cfg = SENTIMENT_CONFIG.get(sentiment, SENTIMENT_CONFIG["neutral"])
    return (
        f'<span class="cs-badge" '
        f'style="background:{cfg["bg"]};color:{cfg["color"]};font-size:.85rem;padding:.35rem .75rem;">'
        f'{cfg["icon"]} {html_lib.escape(sentiment.title())}</span>'
    )


def complexity_badge(complexity: str) -> str:
    cfg = COMPLEXITY_CONFIG.get(complexity, COMPLEXITY_CONFIG["medium"])
    return (
        f'<span class="cs-badge" '
        f'style="background:#f3f4f6;color:{cfg["color"]};font-size:.85rem;padding:.35rem .75rem;">'
        f'⚡ {cfg["label"]} complexity</span>'
    )


def escalation_card(ticket_id: str, department: str, priority: str, reason: str) -> str:
    priority_color = {"High": "#dc2626", "Medium": "#d97706", "Low": "#059669"}.get(priority, "#6b7280")
    return (
        f'<div class="cs-ticket">'
        f'<div class="t-id">🎫 {html_lib.escape(ticket_id)}</div>'
        f'<div class="t-meta">Your case has been escalated to our team.</div>'
        f'<div class="t-row">'
        f'<div class="t-item"><span class="lbl">Department: </span>'
        f'<span class="val">{html_lib.escape(department)}</span></div>'
        f'<div class="t-item"><span class="lbl">Priority: </span>'
        f'<span class="val" style="color:{priority_color}">{html_lib.escape(priority)}</span></div>'
        f'<div class="t-item"><span class="lbl">Status: </span>'
        f'<span class="val" style="color:#d97706">OPEN</span></div>'
        f'</div>'
        f'<div style="margin-top:.6rem;font-size:.8rem;color:#7f1d1d">'
        f'<strong>Reason:</strong> {html_lib.escape(reason)}</div>'
        f'</div>'
    )


def stats_panel(total: int, resolved: int, escalated: int) -> str:
    res_pct = f"{int(100 * resolved / total)}%" if total > 0 else "—"
    esc_pct = f"{int(100 * escalated / total)}%" if total > 0 else "—"
    res_cls = "good" if total > 0 and resolved / total >= 0.7 else "ok" if total > 0 else ""
    cells = [
        (str(total), "Queries"),
        (f'<span class="{res_cls}">{res_pct}</span>', "Resolved"),
        (str(escalated), "Escalated"),
    ]
    body = "".join(
        f'<div class="cs-stat"><div class="sv">{v}</div><div class="sl">{l}</div></div>'
        for v, l in cells
    )
    return f'<div class="cs-stats">{body}</div>'


def footer() -> str:
    return (
        '<div class="cs-foot">Built with LangGraph · '
        'Conditional Workflow · MemorySaver persistence · Groq LLM</div>'
    )
