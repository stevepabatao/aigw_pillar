from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Protocol

JSON = Dict[str, Any]


@dataclass
class Source:
    id: str
    title: str
    url: Optional[str] = None
    published_at: Optional[str] = None  # ISO date string
    chunk_id: Optional[str] = None
    text: Optional[str] = None
    score: Optional[float] = None
    meta: JSON = field(default_factory=dict)


@dataclass
class Message:
    role: str  # "system" | "user" | "assistant"
    content: str


@dataclass
class RunContext:
    tenant_id: str
    bot_id: str
    user_id: Optional[str] = None
    trace_id: Optional[str] = None
    now_iso: Optional[str] = None

    budget: JSON = field(default_factory=dict)
    flags: JSON = field(default_factory=dict)

    # Shared blackboard state across pillars/policies
    state: JSON = field(default_factory=dict)


@dataclass
class RunResult:
    answer: str
    sources: List[Source] = field(default_factory=list)
    meta: JSON = field(default_factory=dict)


class Step(Protocol):
    name: str

    async def __call__(self, ctx: RunContext, input: JSON) -> JSON: ...
