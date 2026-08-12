"""
OWNED BY M2. Minimal Streamlit chat UI for the AI Coding Tutor.
"""

import streamlit as st

from graph import app

st.title("AI Coding Tutor")

if "history" not in st.session_state:
    st.session_state.history = []
if "hint_level" not in st.session_state:
    st.session_state.hint_level = 1

code = st.text_area("Paste your code (optional)", height=180)
difficulty = st.selectbox("Difficulty", ["beginner", "intermediate"])

for turn in st.session_state.history:
    with st.chat_message(turn["role"]):
        st.markdown(turn["content"])

query = st.chat_input("Ask your coding question...")

if query:
    st.session_state.history.append({"role": "user", "content": query})

    is_hint = "hint" in query.lower() or "stuck" in query.lower()
    if is_hint:
        st.session_state.hint_level = min(st.session_state.hint_level + 1, 3)
    else:
        st.session_state.hint_level = 1

    result = app.invoke(
        {
            "query": query,
            "code": code,
            "difficulty": difficulty,
            "hint_level": st.session_state.hint_level,
        }
    )

    response = result.get("response", "")
    st.session_state.history.append({"role": "assistant", "content": response})

    with st.chat_message("assistant"):
        st.markdown(response)
        caption = f"agent: {result.get('agent_used', 'unknown')}"
        sources = result.get("sources")
        if sources:
            caption += f" | sources: {', '.join(s.get('title', '?') for s in sources)}"
        st.caption(caption)
