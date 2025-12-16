# AIGW Pillars 🧠⚙️
**A Universal Policy & Orchestration Library for Agentic AI Gateways**

`aigw_pillars` is a **framework-agnostic, production-ready library** that enforces **agentic AI best practices** at the **AI Gateway layer**, not inside prompts or individual agents.

It implements the **14 key pillars of Agentic AI** as **executable primitives** and **hard policies**, enabling you to build reliable, multi-tenant, cost-aware, and auditable AI systems across any LLM or vector database.

---

## ✨ Why AIGW Pillars Exists

Most agentic systems today suffer from:
- Logic buried in prompts
- Inconsistent behavior across agents
- Weak tenant isolation
- No enforceable safety or budget limits
- Framework lock-in

**AIGW Pillars fixes this by moving intelligence enforcement to the gateway.**

> **Policies define what is allowed**  
> **Pillars define how intelligence emerges**  
> **Agents simply do work**

---

## 🧱 What This Library Provides

### The 14 Pillars of Agentic AI

1. Parallel Tool Use  
2. Hypothesis Branching  
3. Parallel Evaluation  
4. Speculative Execution  
5. Hierarchical Agent Teams  
6. Competitive Ensembles  
7. Assembly Line Execution  
8. Blackboard Memory  
9. Redundant Execution  
10. Query Expansion  
11. Sharded Retrieval  
12. Hybrid Fusion  
13. Context Preprocessing  
14. Multi-Hop Retrieval  

---

## 🔐 Hard Policy Enforcement

- Multi-tenant isolation
- Budget & token limits
- “No evidence, no claim”
- Staleness detection
- Human-in-the-loop checkpoints

---

## 🧩 Supported Providers

### LLMs
- OpenAI
- Azure OpenAI
- Ollama
- HuggingFace
- DeepSeek
- Gemini

### Vector Databases
- Zilliz / Milvus
- Pinecone
- MongoDB Atlas Vector Search

---

## 🏗️ Architecture Overview

Client → AI Gateway → **AIGW Pillars** → LLMs / Vector DBs / Tools

---

## 🚀 Quick Start

```python
from aigw_pillars import Runner, RunContext
from aigw_pillars.policies import MultiTenantIsolation, BudgetPolicy
from aigw_pillars.adapters.llm.azure_openai import AzureOpenAIAdapter
from aigw_pillars.adapters.retriever.milvus import MilvusRetriever

runner = Runner(
    llm=AzureOpenAIAdapter(...),
    retriever=MilvusRetriever(...),
    tools={},
    policies=[
        MultiTenantIsolation(),
        BudgetPolicy(),
    ],
)

ctx = RunContext(tenant_id="tenant_1", bot_id="sales")
result = await runner.run(ctx, "Find condos near BGC under 6M")
print(result.answer)
```

---

## 🧠 Philosophy

> Prompts are not policies.  
> Agents are not systems.  
> Intelligence must be enforced, not hoped for.

---

## 📜 License

MIT
