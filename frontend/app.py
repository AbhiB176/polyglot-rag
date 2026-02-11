"""
Streamlit frontend for the Polyglot-RAG Assistant.

Communicates with the FastAPI backend at http://localhost:8000.
"""

import json
import streamlit as st
import httpx

# ── Configuration ─────────────────────────────────────────────────────────────
API_URL = "http://localhost:8000"

# ── Page setup ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Polyglot-RAG Assistant",
    page_icon="📚",
    layout="centered",
)

st.title("📚 Polyglot-RAG Assistant")
st.caption("Ask documentation questions about **Python**, **Java**, or **JavaScript**.")

# ── Session state for chat history ────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []

# ── Render existing chat history ──────────────────────────────────────────────
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ── Chat input ────────────────────────────────────────────────────────────────
if prompt := st.chat_input("Ask a documentation question…"):
    # Display user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Call backend
    with st.chat_message("assistant"):
        status_container = st.status("Thinking...", expanded=True)
        response_placeholder = st.empty()
        answer = ""

        try:
            with httpx.stream("POST", f"{API_URL}/query", json={"query": prompt}, timeout=120.0) as resp:
                resp.raise_for_status()
                for line in resp.iter_lines():
                    if line:
                        data = json.loads(line)
                        if data["type"] == "status":
                            status_container.markdown(data["content"])
                        elif data["type"] == "answer":
                            answer = data["content"]
                            status_container.update(label="Done!", state="complete", expanded=False)
                            response_placeholder.markdown(answer)
        
        except httpx.HTTPError as exc:
            status_container.update(label="Error", state="error")
            st.error(f"Backend error: {exc}")
        except Exception as exc:
            status_container.update(label="Error", state="error")
            st.error(f"Unexpected error: {exc}")

    if answer:
        st.session_state.messages.append({"role": "assistant", "content": answer})
