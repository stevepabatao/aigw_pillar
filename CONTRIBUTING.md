# Contributing to AIGW Pillars

Thank you for your interest in contributing to **AIGW Pillars** 🎉  
This project aims to provide a **production-grade, framework-agnostic agentic AI gateway library**.

---

## 🧭 Guiding Principles

- Gateway-first enforcement (no logic buried in prompts)
- Framework-agnostic design
- Safe-by-default (policies > agents)
- Explicit over implicit behavior
- Production realism over demos

---

## 🧑‍💻 How to Contribute

### 1. Fork & Clone
```bash
git clone https://github.com/<your-username>/aigw-pillars.git
cd aigw-pillars
```

### 2. Create a Branch
```bash
git checkout -b feat/my-feature
```

### 3. Coding Standards
- Python 3.10+
- Type hints required
- Async-first design
- No framework lock-in
- No logic hidden in prompts

### 4. Commit Convention
We follow **Conventional Commits**:

```
feat: add pinecone retriever
fix: handle embedding dim mismatch
docs: improve architecture docs
chore: update dependencies
```

### 5. Testing
```bash
pytest
```

### 6. Pull Requests
- Explain **why**, not just **what**
- Reference issues when applicable
- Include docs/diagrams if behavior changes

---

## 🧩 What to Contribute

- Retriever adapters
- LLM adapters
- New policies or pillars
- Documentation & diagrams
- Performance improvements

---

## 📜 License

By contributing, you agree that your contributions will be licensed under the **MIT License**.
