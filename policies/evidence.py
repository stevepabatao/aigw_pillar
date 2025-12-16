from __future__ import annotations
from dataclasses import dataclass
from typing import List
from .policy import Policy
from ..core.types import RunContext, RunResult
from ..core.errors import EvidenceViolation


@dataclass
class NoEvidenceNoClaim(Policy):
    """
    Enforces that factual answers must be backed by sources.
    Baseline mode:
      - if answer looks factual and sources are empty => violation
    You can upgrade to sentence-level evidence mapping later.
    """

    name: str = "no_evidence_no_claim"
    block_on_violation: bool = True
    allow_without_sources_if: List[str] = None

    async def after(self, ctx: RunContext, result: RunResult) -> RunResult:
        text = (result.answer or "").lower()
        allow = self.allow_without_sources_if or []
        if any(x.lower() in text for x in allow):
            return result

        looks_factual = any(m in text for m in ["according to", "data", "study", "percent", "statistics", "in 20", "was", "were"])
        if looks_factual and not result.sources:
            if self.block_on_violation:
                raise EvidenceViolation("Answer appears factual but no sources were provided.")
            # degrade safely
            result.meta["evidence_warning"] = True
            result.answer = (
                "I can’t make factual claims here without citing sources. "
                "I can retrieve evidence first, then answer precisely."
            )
        return result

