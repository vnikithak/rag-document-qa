import streamlit as st
import tempfile
import os
import uuid
import json
from ingest import ingest_pdf, delete_document
from utils import answer_question, get_indexed_documents

st.set_page_config(
    page_title="Document Q&A",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    [data-testid="stSidebar"] { background-color: #1a1a2e; }
    [data-testid="stSidebar"] * { color: #ffffff !important; }
    #MainMenu {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# --- Session state ---
if "chats" not in st.session_state:
    first_id = str(uuid.uuid4())[:8]
    st.session_state.chats = {
        first_id: {"name": "New Chat", "messages": []}
    }
    st.session_state.current_chat_id = first_id

if "uploaded_docs" not in st.session_state:
    with st.spinner("Loading documents from database..."):
        st.session_state.uploaded_docs = get_indexed_documents()

# --- Sidebar ---
with st.sidebar:
    st.markdown("## 📄 Document Q&A")

    if st.button("＋ New Chat", use_container_width=True):
        new_id = str(uuid.uuid4())[:8]
        st.session_state.chats[new_id] = {"name": "New Chat", "messages": []}
        st.session_state.current_chat_id = new_id
        st.rerun()

    st.divider()
    st.markdown("### 💬 Chats")

    for chat_id in list(st.session_state.chats.keys()):
        chat = st.session_state.chats[chat_id]
        is_active = chat_id == st.session_state.current_chat_id
        label = f"**› {chat['name']}**" if is_active else chat["name"]
        if st.button(label, key=f"chat_{chat_id}", use_container_width=True):
            st.session_state.current_chat_id = chat_id
            st.rerun()

    st.divider()
    st.markdown("### 📁 Documents")

    if st.session_state.uploaded_docs:
        for doc in list(st.session_state.uploaded_docs):
            col1, col2 = st.columns([5, 1])
            with col1:
                st.caption(f"📎 {doc}")
            with col2:
                if st.button("🗑", key=f"del_doc_{doc}"):
                    with st.spinner(f"Deleting {doc}..."):
                        delete_document(doc)
                    st.session_state.uploaded_docs.remove(doc)
                    st.rerun()
    else:
        st.caption("No documents yet.")

# --- Main area ---
current_chat = st.session_state.chats[st.session_state.current_chat_id]

col1, col2 = st.columns([7, 3])
with col1:
    st.title("📄 Document Q&A")
    st.caption(f"Current chat: {current_chat['name']}")
with col2:
    st.write("")
    st.write("")
    uploaded_file = st.file_uploader("📤 Upload a PDF", type="pdf")

st.divider()

# Handle upload
if uploaded_file:
    if uploaded_file.name not in st.session_state.uploaded_docs:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(uploaded_file.read())
            tmp_path = tmp.name
        with st.spinner(f"Ingesting '{uploaded_file.name}'..."):
            ingest_pdf(tmp_path, filename=uploaded_file.name)
        os.unlink(tmp_path)
        st.session_state.uploaded_docs.append(uploaded_file.name)
        st.success(f"✅ '{uploaded_file.name}' ready!")
    else:
        st.info(f"'{uploaded_file.name}' is already in the database.")

# Chat messages
for message in current_chat["messages"]:
    with st.chat_message(message["role"]):
        st.write(message["content"])
        if "sources" in message and message["sources"]:
            with st.expander("📎 Sources"):
                for source in message["sources"]:
                    st.write(f"- {source}")

# Chat input
if prompt := st.chat_input("Ask a question about your documents..."):
    if current_chat["name"] == "New Chat":
        current_chat["name"] = prompt[:35] + "..." if len(prompt) > 35 else prompt

    current_chat["messages"].append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            result = answer_question(prompt)
        st.write(result["answer"])
        if result["sources"]:
            with st.expander("📎 Sources"):
                for source in result["sources"]:
                    st.write(f"- {source}")

    current_chat["messages"].append({
        "role": "assistant",
        "content": result["answer"],
        "sources": result["sources"]
    })
    st.rerun()
