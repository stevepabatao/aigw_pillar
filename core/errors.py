from __future__ import annotations


class AIGWPillarsError(Exception):
    """Base error for aigw_pillars."""


class PolicyViolation(AIGWPillarsError):
    """Raised when a policy is violated."""


class BudgetExceeded(PolicyViolation):
    """Raised when budget limits are exceeded."""


class TenantIsolationViolation(PolicyViolation):
    """Raised when tenant isolation is violated."""


class EvidenceViolation(PolicyViolation):
    """Raised when evidence rules fail."""


class HITLPause(AIGWPillarsError):
    """Raised to pause execution for human approval."""

    def __init__(self, stage: str, payload: dict):
        super().__init__(f"HITL pause at stage={stage}")
        self.stage = stage
        self.payload = payload


class ToolError(AIGWPillarsError):
    """Tool invocation failed."""


class RetrievalError(AIGWPillarsError):
    """Retriever invocation failed."""


class LLMError(AIGWPillarsError):
    """LLM invocation failed."""
