"""
OWNED BY M1. Loads environment config and shared constants.

A missing GOOGLE_API_KEY / TAVILY_API_KEY is fine while all agents are dummies
returning hardcoded strings. Nothing here should raise on a missing key — the
real LLM/search calls (added later by other teammates) are responsible for
handling their own missing-credential errors gracefully.
"""

import os

from dotenv import load_dotenv

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")  # may be None during scaffold phase
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")  # may be None during scaffold phase

MODEL_NAME = "gemini-2.0-flash"
EMBED_MODEL = "all-MiniLM-L6-v2"
CHROMA_DIR = "chroma_db"

MAX_REWRITES = 1
SANDBOX_TIMEOUT = 5
