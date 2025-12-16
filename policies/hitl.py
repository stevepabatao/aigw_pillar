from __future__ import annotations
from dataclasses import dataclass
from .policy import Policy
from ..core.errors import HITLPause
from ..core.types import RunContext


@dataclass
class HumanInTheLoop(Policy):
    """
    If flags enable it, you can pause the run at certain stages.
    The runner/pillars will check ctx.flags and raise HITLPause with payload.
    """

    name: str = "human_in_the_loop"
    enabled_flag: str = "hitl_enabled"

    async def before(self, ctx: RunContext) -> None:
        # Nothing to do; pillars check ctx.flags.
        return

    @staticmethod
    def pause(ctx: RunContext, stage: str, payload: dict) -> None:
        if ctx.flags.get("hitl_enabled"):
            raise HITLPause(stage=stage, payload=payload)

