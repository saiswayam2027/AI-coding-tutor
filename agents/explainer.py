"""
OWNED BY M2.

Eventually: walks the student's pasted code and explains it in execution order
(not top-to-bottom source order), so control flow, function calls, and loops
are explained in the order they actually run.

Node contract (applies to every agent file in this package):

    def agent_name(state: TutorState) -> dict:
        # Return ONLY the keys you modify. LangGraph merges them into state.
        return {"response": "...", "agent_used": "agent_name"}
"""

from state import TutorState

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage
import config

SYSTEM_PROMPT = """You explain code to someone learning to program.

Rules:
- Walk the code in EXECUTION order, not line order. For a loop, explain what
  happens across iterations, not lines 3,4,5 in sequence.
- Name the concept being used (recursion, comprehension, closure) when it appears.
- Use concrete values. "If nums = [3,1,4], after this line i=0 and total=3"
  teaches more than "the variable is updated."
- Do NOT suggest improvements, do NOT point out bugs. Other agents do that.
- End with exactly one sentence: what this code is for.

Adapt vocabulary to the stated difficulty level. For beginner, avoid
"instantiate", "invoke", "iterable" without explaining them first."""


def explainer(state: TutorState) -> dict:
    code = state.get("code", "")
    difficulty = state.get("difficulty", "beginner")
    problem_statement = state.get("problem_statement", "")
    
    if len(code) > 8000:
        code = code[:8000] + "\n\n... [Code truncated due to length. I will explain the first part.]"
        
    if not code.strip():
        return {
            "response": "Please provide some code for me to explain.",
            "agent_used": "explainer",
        }
        
    llm = ChatGoogleGenerativeAI(model=config.MODEL_NAME)
    
    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=f"Difficulty: {difficulty}\n\nProblem Statement:\n{problem_statement}\n\nCode to explain:\n```\n{code}\n```")
    ]
    
    try:
        response = llm.invoke(messages)
        result_text = response.content
    except Exception as e:
        result_text = f"An error occurred while trying to explain the code: {str(e)}"
        
    return {
        "response": result_text,
        "agent_used": "explainer",
    }
