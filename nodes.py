"""nodes.py — backward-compatibility shim.

Re-exports all node functions from the nodes/ package so any code that imports
`from nodes import ...` (e.g., notebooks or older scripts) still works.
"""
from nodes.classify import classify_request, analyze_complexity
from nodes.faq import faq_resolver, response_generator
from nodes.billing import billing_support
from nodes.technical import technical_support
from nodes.escalation import quality_checker, escalation_decision, human_escalation

__all__ = [
    "classify_request",
    "analyze_complexity",
    "faq_resolver",
    "response_generator",
    "billing_support",
    "technical_support",
    "quality_checker",
    "escalation_decision",
    "human_escalation",
]
