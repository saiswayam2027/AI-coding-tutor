"""
OWNED BY M2. Premium Streamlit chat UI for the AI Coding Tutor.
"""

import streamlit as st
from streamlit_ace import st_ace
from graph import invoke_graph
from tools.sandbox import run_code

st.set_page_config(page_title="AI Coding Tutor", layout="wide")

# Inject premium CSS
st.markdown("""
<style>
    /* Reduce top padding to fit on laptop */
    .block-container {
        padding-top: 2rem !important;
        padding-bottom: 1rem !important;
    }
    
    /* Main background */
    .stApp {
        background-color: #0e1117;
        color: #fafafa;
        font-family: 'Inter', sans-serif;
    }
    
    /* Input fields styling */
    .stTextArea textarea {
        background-color: #1a1c23;
        border: 1px solid #333842;
        border-radius: 8px;
        color: #e2e8f0;
    }
    .stTextArea textarea:focus {
        border-color: #5c6bc0;
        box-shadow: 0 0 0 1px #5c6bc0;
    }
    
    /* Subheaders */
    h3 {
        color: #8b9bb4;
        font-weight: 500;
        font-size: 1.1rem;
        margin-bottom: 0.5rem;
    }
    
    /* Headers */
    h1 {
        background: -webkit-linear-gradient(45deg, #5c6bc0, #b39ddb);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 700;
    }
    
    /* Chat bubbles */
    .stChatMessage {
        background-color: #1a1c23 !important;
        border: 1px solid #2a2d36 !important;
        border-radius: 8px !important;
        padding: 1rem !important;
        margin-bottom: 1rem !important;
    }
</style>
""", unsafe_allow_html=True)

st.title("AI Coding Tutor")

if "history" not in st.session_state:
    st.session_state.history = []
if "hint_level" not in st.session_state:
    st.session_state.hint_level = 1
if "problem_statement" not in st.session_state:
    st.session_state.problem_statement = ""
if "code" not in st.session_state:
    st.session_state.code = ""

# Layout
col1, col2 = st.columns([1, 1.2], gap="large")

with col1:
    hcol1, hcol2, hcol3 = st.columns([0.55, 0.25, 0.2])
    with hcol1:
        st.markdown("### Context & Code")
    with hcol2:
        difficulty = st.selectbox("Difficulty", ["beginner", "intermediate"], label_visibility="collapsed")
    with hcol3:
        if st.button("New Problem", use_container_width=True):
            st.session_state.hint_level = 1
            st.session_state.problem_statement = ""
            st.session_state.code = ""
            st.session_state.history = []
            st.rerun()
        
    st.session_state.problem_statement = st.text_area(
        "Problem Statement", 
        value=st.session_state.problem_statement,
        height=100, 
        placeholder="Paste the problem you are trying to solve here..."
    )
    
    st.markdown("<p style='color: #8b9bb4; font-weight: 500; font-size: 0.95rem; margin-top: 0.5rem; margin-bottom: 0.2rem;'>Your Code</p>", unsafe_allow_html=True)
    st.session_state.code = st_ace(
        value=st.session_state.code,
        language="python",
        theme="twilight",
        keybinding="vscode",
        font_size=13,
        tab_size=4,
        height=320,
        show_gutter=True,
        show_print_margin=False,
        wrap=True,
        auto_update=False
    )
    
    # Run Code Integration
    if st.button("▶ Run Code", type="primary", use_container_width=True):
        if not st.session_state.code.strip():
            st.warning("Please enter some code to run.")
        else:
            with st.spinner("Executing in Sandbox..."):
                sandbox_result = run_code(st.session_state.code)
                if sandbox_result["ok"]:
                    st.success("Execution Successful")
                    if sandbox_result["stdout"]:
                        st.code(sandbox_result["stdout"], language="text")
                    else:
                        st.caption("No output printed.")
                else:
                    st.error(f"{sandbox_result.get('error_type', 'Execution Error')}")
                    if sandbox_result.get("message"):
                        st.write(f"**{sandbox_result['message']}**")
                    if sandbox_result.get("traceback"):
                        with st.expander("Show Traceback"):
                            st.code(sandbox_result["traceback"], language="python")
    
with col2:
    st.markdown("### Ask the Tutor")
    
    # Chat container
    chat_container = st.container(height=480, border=False)
    
    with chat_container:
        for turn in st.session_state.history:
            with st.chat_message(turn["role"]):
                st.markdown(turn["content"])
                if "caption" in turn:
                    st.caption(turn["caption"])

    query = st.chat_input("Ask your coding question...")
    
    if query:
        last_agent = ""
        if st.session_state.history:
            last_turn = st.session_state.history[-1]
            if last_turn["role"] == "assistant":
                last_agent = last_turn.get("agent_used", "")

        # If the previous turn was a hint, ANY follow-up in this thread is
        # treated as "wants more help on the same problem" — including
        # "give me the full code" — so it escalates rather than resetting.
        # We don't try to keyword-match the request; the wording is too
        # varied to catch reliably. hint_level only resets to 1 via the
        # explicit "New Problem" action below (or on first-ever hint use,
        # since it defaults to 1 in session_state init).
        if last_agent == "hint":
            st.session_state.hint_level = min(st.session_state.hint_level + 1, 3)

        st.session_state.history.append({"role": "user", "content": query})
        
        with chat_container:
            with st.chat_message("user"):
                st.markdown(query)

        result = invoke_graph(
            {
                "problem_statement": st.session_state.problem_statement,
                "query": query,
                "code": st.session_state.code,
                "difficulty": difficulty,
                "hint_level": st.session_state.hint_level,
            }
        )

        response = result.get("response", "")
        agent_used = result.get("agent_used", "unknown")
        
        caption = f"agent: {agent_used}"
        sources = result.get("sources")
        if sources:
            source_texts = [f"{s.get('title', '?')} (origin: {s.get('origin', 'unknown')})" for s in sources]
            caption += f" | sources: {', '.join(source_texts)}"

        st.session_state.history.append({
            "role": "assistant",
            "content": response,
            "caption": caption,
            "agent_used": agent_used
        })

        with chat_container:
            with st.chat_message("assistant"):
                st.markdown(response)
                st.caption(caption)

