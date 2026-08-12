# AI Coding Tutor

A powerful, multi-agent AI coding tutor built on LangGraph. This intelligent tutor helps users learn Python by providing progressive hints, conceptual explanations, code optimizations, and active error detection—without ever simply handing over the final solution.

The system uses an **Adaptive Retrieval-Augmented Generation (RAG)** pipeline to ground its advice in actual Python documentation and real-time web searches.

## Features

- **Multi-Agent Orchestration**: An intelligent LLM router automatically classifies user questions into one of six distinct intents (`concept`, `explain`, `error`, `hint`, `optimize`, or `unclear`) and dispatches the query to a specialized agent.
- **Adaptive RAG**: The tutor actively grades its own document retrieval results. If local documentation isn't enough, it will rewrite the query or search the live web (Tavily/DuckDuckGo) to ensure grounded answers.
- **Local Sandbox Execution**: The Error Detective agent securely compiles and runs user code in an isolated process to catch and explain runtime exceptions natively.
- **Premium UI**: A sleek, dark-themed Streamlit interface featuring a fully functional code editor built with `streamlit-ace`.

---

## 🚀 Quickstart & Setup

### 1. Installation

```bash
git clone <this-repo-url>
cd ai-coding-tutor
python -m venv venv

# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Environment Variables
Create a `.env` file in the root of the project and add your API keys:
```env
GOOGLE_API_KEY=your_gemini_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here
```

### 3. Populate the Knowledge Base
Before using the tutor, you must ingest the Python documentation into the local ChromaDB vector database so the RAG layer can retrieve context:
```bash
python -m knowledge.ingest
```

### 4. Run the Application
Start the interactive Streamlit UI:
```bash
streamlit run app.py
```

---

## System Architecture

The AI Coding Tutor heavily utilizes LangGraph to coordinate its agents and subgraphs.

### 1. Top-Level Router Graph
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

### 2. Adaptive RAG Subgraph (Knowledge)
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

---

## Project Structure & File Ownership

The project was developed modularly, with specific responsibilities divided among team members:

| Module | Files | Responsibility |
|---|---|---|
| **Orchestration** (M1) | `graph.py`, `state.py`, `config.py`, `agents/router.py` | Top-level LangGraph logic and LLM-based intent routing. |
| **UI & Explanations** (M2) | `app.py`, `agents/explainer.py`, `agents/concept.py` | Premium Streamlit user interface and the Concept/Explainer agents. |
| **Error Handling** (M3) | `agents/error_detective.py`, `tools/sandbox.py`, `tests/` | Subprocess code execution sandbox and runtime trace explanation. |
| **Tutor Logic** (M4) | `agents/hint.py`, `agents/optimizer.py` | Progressive three-tier hints and Big-O code optimization. |
| **Adaptive RAG** (M5) | `knowledge/` | ChromaDB retrieval, ingestion, self-grading, and web search fallback. |
