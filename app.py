import streamlit as st, tempfile, os
from ocr_utils import extract_any
from metadata import extract_metadata
from llm import summarize, ask
import db

st.set_page_config(page_title="Hindi Gov Doc AI", layout="wide")
st.title("📄 Hindi Government Document Assistant")

tab1, tab2 = st.tabs(["Process Document", "Search Past Documents"])

with tab1:
    f = st.file_uploader("Upload image or PDF", type=["pdf", "png", "jpg", "jpeg"])
    force = st.checkbox("Force OCR (use for PDFs with garbled Hindi)")
    if f and st.button("Process"):
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(f.name)[1]) as t:
            t.write(f.read()); path = t.name
        with st.spinner("Reading document (OCR can take a few minutes)..."):
            text, mode = extract_any(path, force_ocr=force)
        meta = extract_metadata(text)
        with st.spinner("Summarizing..."):
            summary = summarize(text)
        db.save(f.name, meta, text, summary)
        st.session_state.update(text=text, meta=meta, summary=summary, mode=mode)

    if "text" in st.session_state:
        st.caption(f"Extraction mode: {st.session_state['mode']}")
        st.subheader("Metadata"); st.json(st.session_state["meta"])
        st.subheader("AI Summary"); st.json(st.session_state["summary"])
        with st.expander("Raw extracted text"):
            st.text(st.session_state["text"])
        q = st.text_input("Ask a question about this document")
        if q:
            st.write(ask(st.session_state["text"], q))

with tab2:
    kw = st.text_input("Search keyword")
    if kw:
        for row in db.search(kw):
            st.write(row)