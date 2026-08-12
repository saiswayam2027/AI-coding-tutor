"""
OWNED BY M1. Loads environment config, shared constants, and the shared
Gemini client wrapper other agents call into.

A missing GOOGLE_API_KEY / TAVILY_API_KEY is fine while an agent is still a
dummy returning hardcoded strings — get_llm_response() only raises once
something actually calls it without a configured key, and callers are
responsible for catching that and degrading gracefully.
"""

import os

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")  # may be None during scaffold phase
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")  # may be None during scaffold phase

MODEL_NAME = "gemini-flash-lite-latest"  # gemini-2.0/2.5-flash retired for new API keys;
# gemini-flash-latest resolves to gemini-3.6-flash, whose free tier is 5 req/min —
# too low to run this test suite. The lite alias has a workable free-tier quota.
EMBED_MODEL = "all-MiniLM-L6-v2"
CHROMA_DIR = "chroma_db"

MAX_REWRITES = 1
SANDBOX_TIMEOUT = 5

_llm = None


def _get_llm() -> ChatGoogleGenerativeAI:
    global _llm
    if _llm is None:
        _llm = ChatGoogleGenerativeAI(model=MODEL_NAME, google_api_key=GOOGLE_API_KEY, temperature=0)
    return _llm


def get_llm_response(prompt: str, system: str | None = None) -> str:
    """Calls the shared Gemini model and returns its raw text response.

    Raises on any failure (missing key, network, API error) — callers decide
    how to degrade gracefully, since the right fallback differs per agent.
    """
    messages = []
    if system:
        messages.append(SystemMessage(content=system))
    messages.append(HumanMessage(content=prompt))
    result = _get_llm().invoke(messages)
    return result.content


def call_llm(system: str, user: str) -> str:
    """Alias of get_llm_response() with (system, user) keyword names — same
    client, same raise-on-failure contract, just the naming other agents
    independently settled on."""
    return get_llm_response(user, system=system)
