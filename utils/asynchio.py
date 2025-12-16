from __future__ import annotations
import asyncio
from typing import Awaitable, Callable, Optional, TypeVar

T = TypeVar("T")


async def with_timeout(awaitable: Awaitable[T], timeout_s: float, *, on_timeout: Optional[Callable[[], Exception]] = None) -> T:
    try:
        return await asyncio.wait_for(awaitable, timeout=timeout_s)
    except asyncio.TimeoutError:
        if on_timeout:
            raise on_timeout()
        raise
