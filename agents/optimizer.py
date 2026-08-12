"""
Optimizer Agent — M4

Analyzes working code and proposes a better approach, grounded in RAG so it
cites real stdlib tools instead of inventing plausible-sounding ones.

Contract:
    optimizer(state: TutorState) -> dict
        Returns only the keys it modifies:
        "response", "agent_used", "context", "sources", "used_web_search".
"""

from state import TutorState
from knowledge import get_context
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage
import config


OPTIMIZER_SYSTEM_PROMPT = """You are a code optimization tutor. Given working
code, respond in EXACTLY this structure, with these five headers:

1. Current complexity: state the time and space complexity of the code as given.
2. Bottleneck: name the specific operation causing the cost (e.g. "the nested
   loop performs an O(n) lookup for every element, giving O(n^2) overall").
3. Better approach: describe the improved approach in words and state its new
   complexity.
4. Rewrite: show the improved code.
5. Trade-off: state what is gained or lost (readability, memory, constant-factor
   overhead) — or say plainly if the original naive version is actually fine
   for realistic input sizes.

Use the provided reference context to name the correct stdlib tool by name
when one applies (e.g. collections.Counter, bisect, functools.lru_cache,
heapq). Do NOT invent a stdlib function, module, or method that does not
exist — if the reference context doesn't support a specific claim, describe
the approach in plain terms instead of naming a tool.

Keep the whole response under 200 words.
"""


def optimizer_node(state: dict) -> dict:
    """LangGraph node. Reads state['query'] and state.get('code', '')."""
    query = state.get("query", "")
    code = state.get("code", "")
    problem_statement = state.get("problem_statement", "")

    rag = get_context(
        f"stdlib tool or technique relevant to optimizing: {query}",
        allow_web=True,
    )

    user_prompt = (
        f"User's code:\n{code}\n\n"
        f"User's request: {query}\n\n"
        f"Problem Statement:\n{problem_statement}\n\n"
        f"Reference context:\n{rag['context']}"
    )

    llm = ChatGoogleGenerativeAI(model=config.MODEL_NAME)
    
    messages = [
        SystemMessage(content=OPTIMIZER_SYSTEM_PROMPT),
        HumanMessage(content=user_prompt)
    ]
    
    try:
        response = llm.invoke(messages)
        response_text = response.content
    except Exception as e:
        response_text = f"Error generating optimization: {e}"

    return {
        "response": response_text,
        "agent_used": "optimizer",
        "context": rag.get("context", ""),
        "sources": rag.get("sources", []),
        "used_web_search": rag.get("used_web_search", False),
    }

optimizer = optimizer_node

if __name__ == "__main__":
    # Quick manual smoke test — run `python -m agents.optimizer` directly.
    bubble_sort_code = (
        "def bubble_sort(a):\n"
        "    for i in range(len(a)):\n"
        "        for j in range(len(a) - 1):\n"
        "            if a[j] > a[j + 1]:\n"
        "                a[j], a[j + 1] = a[j + 1], a[j]\n"
        "    return a"
    )
    result = optimizer({"query": "make this better", "code": bubble_sort_code})
    print(result["response"])
    print("\nSources:", result.get("sources"))
    print("Used web search:", result.get("used_web_search"))
