"""tools.py — backward-compatibility shim.

Re-exports all support tools from the tools/ package so any code that imports
`from tools import ...` (e.g., older notebooks) still works.
"""
from tools.faq_tool import faq_search_tool, search_faq, FAQ_KB
from tools.policy_tool import policy_tool, get_policy
from tools.search_tool import web_search_tool, run_web_search
from tools.ticket_tool import ticket_generator_tool, create_ticket, get_ticket

__all__ = [
    "faq_search_tool",
    "search_faq",
    "FAQ_KB",
    "policy_tool",
    "get_policy",
    "web_search_tool",
    "run_web_search",
    "ticket_generator_tool",
    "create_ticket",
    "get_ticket",
]
