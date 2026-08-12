# System Architecture

## 1. Top-level router graph

```mermaid
graph TD
    U[User: code + question] --> R{Router Agent}
    R -->|concept| CA[Concept Tutor Agent]
    R -->|explain| EA[Code Explainer Agent]
    R -->|error| ER[Error Detective Agent]
    R -->|hint| HA[Hint Agent]
    R -->|optimize| OA[Optimizer Agent]
    R -->|unclear| FB[Fallback / Clarify]

    CA --> KB[[Knowledge Subgraph]]
    ER --> KB
    OA --> KB

    KB --> OUT[Response Formatter]
    EA --> OUT
    HA --> OUT
    FB --> OUT
    OUT --> UI[Streamlit UI]

    style KB fill:#e8f0fe,stroke:#4285f4,stroke-width:2px
    style R fill:#fff4e5,stroke:#f59e0b,stroke-width:2px
```

## 2. Adaptive RAG subgraph

```mermaid
graph TD
    Q[Query from calling agent] --> RT[Retriever Agent<br/>ChromaDB / Python docs]
    RT --> GR{Grader Agent<br/>Is context sufficient?}

    GR -->|Sufficient| SY[Synthesizer Agent]
    GR -->|Partial – bad query| RW[Query Rewriter Agent]
    GR -->|Insufficient / out of scope| WS[Web Search Agent<br/>Tavily or DuckDuckGo]

    RW --> RT2[Retriever Agent<br/>retry, max 1x]
    RT2 --> GR2{Grader Agent}
    GR2 -->|Sufficient| SY
    GR2 -->|Still insufficient| WS

    WS --> SY
    SY --> HC{Groundedness Checker}
    HC -->|Grounded| OUT[Return context + citations]
    HC -->|Unsupported claims| SY2[Re-synthesize, strict mode]
    SY2 --> OUT

    style GR fill:#fff4e5,stroke:#f59e0b
    style GR2 fill:#fff4e5,stroke:#f59e0b
    style HC fill:#fce8e6,stroke:#ea4335
    style WS fill:#e6f4ea,stroke:#34a853
```

## 3. Error detection flow

```mermaid
graph LR
    C[User code] --> S{compile}
    S -->|SyntaxError| SE[Extract lineno, offset, msg]
    S -->|OK| X{exec in sandbox<br/>timeout 5s}
    X -->|Exception| RE[Capture traceback]
    X -->|Clean| LG[No crash → check logic]
    SE --> LLM[LLM: explain + fix]
    RE --> LLM
    LG --> LLM
    LLM --> O[Plain-language cause,<br/>line number, suggested fix]
```

## 4. File-ownership table

| Owner | Files owned | Primary deliverable |
|---|---|---|
| **M1** | `graph.py`, `state.py`, `config.py`, `agents/router.py` | Orchestration + integration lead |
| **M2** | `agents/explainer.py`, `agents/concept.py`, `app.py`, `docs/` | Two agents + UI + documentation |
| **M3** | `agents/error_detective.py`, `tools/sandbox.py`, `tests/` | Error detection + test harness |
| **M4** | `agents/hint.py`, `agents/optimizer.py` | Two agents + golden test cases |
| **M5** | `knowledge/*` | Entire adaptive RAG subgraph |
