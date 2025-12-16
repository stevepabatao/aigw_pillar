from aigw_pillars import Runner, RunnerConfig, RunContext
from aigw_pillars.policies.multi_tenant import MultiTenantIsolation
from aigw_pillars.policies.budget import BudgetPolicy
from aigw_pillars.policies.evidence import NoEvidenceNoClaim
from aigw_pillars.policies.staleness import StalenessPolicy

runner = Runner(
  llm=YourLLMAdapter(),
  retriever=YourRetrieverAdapter(),
  tools={"http": YourHttpTool(), "search": YourSearchTool()},
  policies=[
    MultiTenantIsolation(),
    BudgetPolicy(max_tool_calls=10, max_hops=3),
    NoEvidenceNoClaim(block_on_violation=False),
    StalenessPolicy(require_n_newer_than=2, max_age_days=180),
  ],
  config=RunnerConfig(max_plans=4, retrieval_hops=2)
)

ctx = RunContext(tenant_id="t1", bot_id="sales", user_id="u1", flags={"hitl_enabled": False})
result = await runner.run(ctx, "What condos are near BGC under 6M?")
print(result.answer)
