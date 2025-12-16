from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from .policy import Policy
from ..core.types import RunContext, RunResult


def _parse_iso(dt: str) -> datetime | None:
    try:
        # tolerate Z
        s = dt.replace("Z", "+00:00")
        d = datetime.fromisoformat(s)
        if d.tzinfo is None:
            d = d.replace(tzinfo=timezone.utc)
        return d.astimezone(timezone.utc)
    except Exception:
        return None


@dataclass
class StalenessPolicy(Policy):
    """
    Adds staleness warnings if not enough sources are fresh.
    Does not block by default (you can choose to block in your gateway).
    """

    name: str = "staleness_policy"
    require_n_newer_than: int = 2
    max_age_days: int = 180
    warn_only: bool = True

    async def after(self, ctx: RunContext, result: RunResult) -> RunResult:
        cutoff = datetime.now(timezone.utc) - timedelta(days=self.max_age_days)

        fresh = 0
        total_dated = 0
        for s in result.sources:
            if s.published_at:
                total_dated += 1
                d = _parse_iso(s.published_at)
                if d and d >= cutoff:
                    fresh += 1

        if total_dated == 0:
            # no dating info - warn
            result.meta["staleness"] = {
                "status": "unknown",
                "fresh_sources": fresh,
                "required": self.require_n_newer_than,
                "max_age_days": self.max_age_days,
            }
            return result

        if fresh < self.require_n_newer_than:
            result.meta["staleness"] = {
                "status": "insufficient_fresh_sources",
                "fresh_sources": fresh,
                "required": self.require_n_newer_than,
                "max_age_days": self.max_age_days,
            }
        else:
            result.meta["staleness"] = {"status": "ok", "fresh_sources": fresh}
        return result

