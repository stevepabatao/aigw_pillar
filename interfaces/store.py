from __future__ import annotations
from typing import Any, Dict, Optional, Protocol


class KVStore(Protocol):
    """
    Optional pluggable store for blackboard persistence (Redis, DB, etc.).
    """

    async def get(self, key: str) -> Optional[Dict[str, Any]]: ...
    async def set(self, key: str, value: Dict[str, Any], *, ttl_seconds: Optional[int] = None) -> None: ...
