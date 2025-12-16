# Execution Flow Diagram (Mermaid)

```mermaid
sequenceDiagram
    participant U as User
    participant G as AI Gateway
    participant P as Policies
    participant R as Runner
    participant L as LLM

    U->>G: Request
    G->>P: Enforce before()
    P->>R: Execute
    R->>L: Generate / Retrieve
    L-->>R: Response
    R->>P: Enforce after()
    P-->>G: Final Answer
```
