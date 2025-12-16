from __future__ import annotations
from dataclasses import dataclass
from .policy import Policy
from ..core.errors import TenantIsolationViolation
from ..core.types import RunContext, RunResult


@dataclass
class MultiTenantIsolation(Policy):
    """
    Ensures tenant_id is always set and sources match the tenant.
    For stronger enforcement, also enforce tenant filters in your Retriever adapter.
    """

    name: str = "multi_tenant_isolation"
    source_tenant_meta_key: str = "tenant_id"

    async def before(self, ctx: RunContext) -> None:
        if not ctx.tenant_id:
            raise TenantIsolationViolation("tenant_id is required")

    async def after(self, ctx: RunContext, result: RunResult) -> RunResult:
        key = self.source_tenant_meta_key
        for s in result.sources:
            t = s.meta.get(key)
            if t is not None and t != ctx.tenant_id:
                raise TenantIsolationViolation(f"Source tenant mismatch: {s.id} meta[{key}]={t} ctx.tenant_id={ctx.tenant_id}")
        return result

