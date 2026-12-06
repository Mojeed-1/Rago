from __future__ import annotations

import os
import shutil
import uuid
from pathlib import Path

import streamlit as st

from ansar.rag import RAGEngine


st.set_page_config(page_title="ANSAR RAG", page_icon="A", layout="wide")
st.title("ANSAR Document Assistant")
st.caption("Private-document RAG with tenant isolation and evidence citations")

tenant_id = os.getenv("ANSAR_TENANT_ID", "public")
data_dir = Path(os.getenv("ANSAR_DATA_DIR", "data"))
engine = RAGEngine(data_dir=data_dir, tenant_id=tenant_id)

with st.sidebar:
    st.header("Workspace")
    st.text_input("Tenant", value=tenant_id, disabled=True)
    st.write(f"Indexed chunks: {engine.tenant_chunk_count()}")
    st.divider()
    uploaded = st.file_uploader(
        "Upload PDF, TXT, or Markdown",
        type=["pdf", "txt", "md"],
        accept_multiple_files=False,
    )
    if uploaded:
        upload_dir = data_dir / "uploads"
        upload_dir.mkdir(parents=True, exist_ok=True)
        suffix = Path(uploaded.name).suffix.lower()
        destination = upload_dir / f"{uuid.uuid4()}{suffix}"
        destination.write_bytes(uploaded.getbuffer())
        if st.button("Index document", type="primary"):
            with st.spinner("Chunking and embedding document..."):
                try:
                    count = engine.ingest(
                        destination,
                        document_id=str(uuid.uuid4()),
                        revision="1",
                    )
                    st.success(f"Indexed {count} chunks.")
                except Exception as exc:
                    st.error(str(exc))

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("citations"):
            for citation in message["citations"]:
                st.caption(
                    f"{citation.source} · page {citation.page} · "
                    f"revision {citation.revision}"
                )

question = st.chat_input("Ask a question about your indexed documents")
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Retrieving evidence..."):
            result = engine.answer(question)
        st.markdown(result.answer)
        if result.citations:
            st.subheader("Citations")
            for index, citation in enumerate(result.citations, 1):
                st.markdown(
                    f"{index}. **{citation.source}** — page {citation.page}, "
                    f"revision {citation.revision}"
                )
        st.caption(f"Trace: {result.trace_id}")

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": result.answer,
            "citations": result.citations,
        }
    )
