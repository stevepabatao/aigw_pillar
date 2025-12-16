from __future__ import annotations
from ..core.types import RunContext


def put(ctx: RunContext, key: str, value) -> None:
    ctx.state[key] = value


def get(ctx: RunContext, key: str, default=None):
    return ctx.state.get(key, default)


def append(ctx: RunContext, key: str, value) -> None:
    arr = ctx.state.setdefault(key, [])
    if not isinstance(arr, list):
        raise TypeError(f"blackboard[{key}] is not a list")
    arr.append(value)
