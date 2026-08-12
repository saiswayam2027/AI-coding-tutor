# Architecture

## Top-level graph (implemented)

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

## Adaptive RAG subgraph (NOT YET IMPLEMENTED — owned by M5)

Planned internal expansion of `knowledge.get_context()`. Today it returns a
hardcoded dummy dict; this is the subgraph it should eventually run.

```mermaid
graph TD
    R[retriever] --> Gr[grader]
    Gr -->|sufficient| S[synthesize]
    Gr -->|partial, rewrite_count < MAX_REWRITES| RW[rewrite query] --> R
    Gr -->|insufficient| WS[web search] --> S
    S --> GC[groundedness check]
```

`rewrite_count` is capped by `MAX_REWRITES` (see `config.py`) so a "partial"
grade only triggers one retry before falling through to web search.
