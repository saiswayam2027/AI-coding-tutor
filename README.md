# AI Coding Tutor

A multi-agent AI coding tutor built on LangGraph: a router classifies a
student's question into one of six intents (concept, explain, error, hint,
optimize, unclear) and dispatches to a specialized agent, each grounded by a
shared retrieval layer and backed by a lightweight code sandbox.

## Quickstart

```bash
git clone <this-repo-url>
cd ai-coding-tutor
python -m venv venv
# Windows: venv\Scripts\activate | macOS/Linux: source venv/bin/activate
pip install -r requirements.txt

python graph.py          # smoke test: prints 4 routed dummy responses
streamlit run app.py     # chat UI
```

No API key is required yet — every agent returns a hardcoded dummy response
until its owner replaces the TODO with a real call.

## File ownership

| Owner | Files |
|---|---|
| M1 | `graph.py`, `state.py`, `config.py`, `agents/router.py` |
| M2 | `agents/explainer.py`, `agents/concept.py`, `app.py`, `docs/` |
| M3 | `agents/error_detective.py`, `tools/sandbox.py`, `tests/` |
| M4 | `agents/hint.py`, `agents/optimizer.py` |
| M5 | `knowledge/` |

## Rules

- One file, one owner. Never edit someone else's file — ask in team chat instead.
- Never commit `.env`.
- Run `python graph.py` before every push. If it's broken, fix that first before adding anything else.

## Router graph

```mermaid
graph TD
    A[router] -->|concept| B[concept]
    A -->|explain| C[explainer]
    A -->|error| D[error_detective]
    A -->|hint| E[hint]
    A -->|optimize| F[optimizer]
    A -->|unclear| G[unclear_fallback]
    B --> H[formatter]
    C --> H
    D --> H
    E --> H
    F --> H
    G --> H
    H --> I[END]
```
