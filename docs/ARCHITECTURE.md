# Architecture

AIGW Pillars sits **between clients and AI providers** as an enforcement layer.

```
Client
  ↓
AI Gateway (FastAPI / Spring / Node)
  ↓
AIGW Pillars
  ├── Policies
  ├── Pillars
  ├── Orchestrators
  └── Adapters
  ↓
LLMs / Vector DBs / Tools
```

Key idea:
- **Policies define rules**
- **Pillars define intelligence patterns**
- **Adapters integrate providers**
