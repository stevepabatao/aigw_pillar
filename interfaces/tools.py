from __future__ import annotations
from typing import Any, Dict, Protocol, Optional


class Tool(Protocol):
    name: str

    async def run(self, args: Dict[str, Any], *, metadata: Optional[dict] = None) -> Dict[str, Any]: ...
