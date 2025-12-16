from __future__ import annotations
import asyncio
from typing import Awaitable, Optional


def speculative(task: Awaitable, *, enabled: bool = True) -> Optional[asyncio.Task]:
    """
    Speculative execution: start a task early. Caller may await or cancel.
    """
    if not enabled:
        return None
    return asyncio.create_task(task)
