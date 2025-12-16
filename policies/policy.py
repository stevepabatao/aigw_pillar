from __future__ import annotations
from dataclasses import dataclass
from typing import Awaitable, Callable, List
from ..core.types import RunContext, RunResult

Next = Callable[[RunContext], Awaitable[RunResult]]


@dataclass
class Policy:
    name: str

    async def before(self, ctx: RunContext) -> None:
        return

    async def after(self, ctx: RunContext, result: RunResult) -> RunResult:
        return result

    async def on_error(self, ctx: RunContext, err: Exception) -> Exception:
        return err


def compose(policies: List[Policy], handler: Next) -> Next:
    async def wrapped(ctx: RunContext) -> RunResult:
        for p in policies:
            await p.before(ctx)
        try:
            result = await handler(ctx)
        except Exception as e:
            for p in reversed(policies):
                e = await p.on_error(ctx, e)
            raise e
        for p in reversed(policies):
            result = await p.after(ctx, result)
        return result

    return wrapped

