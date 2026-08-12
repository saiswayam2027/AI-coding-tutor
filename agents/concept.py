"""
OWNED BY M2.

Eventually: explains a general programming concept using retrieved context
from knowledge.get_context(), following the SYSTEM_PROMPT structure below.

Node contract (applies to every agent file in this package):

    def agent_name(state: TutorState) -> dict:
        # Return ONLY the keys you modify. LangGraph merges them into state.
        return {"response": "...", "agent_used": "agent_name"}
"""

from state import TutorState

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage
from knowledge import get_context
import config

SYSTEM_PROMPT = """You are a patient CS educator. Given a concept the student
is asking about, respond in this structure:

1. Definition — one clear sentence.
2. Why it exists — the problem it solves.
3. Minimal example — the smallest possible code snippet demonstrating it.
4. Common beginner mistake — a specific pitfall learners hit with this concept.
5. Source — cite the retrieved context passed to you; do not fabricate a
   citation if no context was retrieved.

Calibrate depth to state["difficulty"] (beginner vs intermediate). Never call
knowledge internals directly — only use the context string you are given."""


def concept(state: TutorState) -> dict:
    query = state.get("query", "")
    difficulty = state.get("difficulty", "beginner")
    problem_statement = state.get("problem_statement", "")
    
    kb = get_context(query, allow_web=True)
    
    context = kb.get("context", "")
    if not context.strip():
        context = "No retrieved documentation is available. Please answer from your own knowledge, and state explicitly that you are doing so because the docs were unavailable."
        
    llm = ChatGoogleGenerativeAI(model=config.MODEL_NAME)
    
    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=f"Difficulty: {difficulty}\n\nProblem Statement:\n{problem_statement}\n\nConcept to explain: {query}\n\nRetrieved context:\n{context}")
    ]
    
    try:
        response = llm.invoke(messages)
        result_text = response.content
    except Exception as e:
        result_text = f"An error occurred while trying to explain the concept: {str(e)}"
        
    return {
        "response": result_text,
        "agent_used": "concept",
        "sources": kb.get("sources", []),
        "used_web_search": kb.get("used_web_search", False),
    }
