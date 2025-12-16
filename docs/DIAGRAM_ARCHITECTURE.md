# Architecture Diagram (Mermaid)

```mermaid
flowchart TD
    Client --> Gateway
    Gateway --> Policies
    Policies --> Pillars
    Pillars --> Orchestrator
    Orchestrator --> LLMs
    Orchestrator --> VectorDBs
    Orchestrator --> Tools
```
