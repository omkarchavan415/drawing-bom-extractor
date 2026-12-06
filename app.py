import json
from pathlib import Path

import streamlit as st
from bom.pipeline import extract_pdf

st.set_page_config(page_title="Drawing parts list", layout="wide")
st.title("Drawing parts list")
upload = st.file_uploader("Choose a mechanical drawing", type=["pdf"])
if upload and st.button("Extract parts", type="primary"):
    st.session_state.pop("result", None)
    try:
        with st.spinner("Reading drawing pages..."):
            st.session_state.result = (upload.file_id, extract_pdf(upload.getvalue(), upload.name))
    except Exception as error:
        st.error(f"Could not read this drawing. {error}")
if upload and "result" in st.session_state and st.session_state.result[0] == upload.file_id:
    result = st.session_state.result[1]
    count = sum(len(b["rows"]) for p in result["pages"] for b in p["boms"])
    st.write(f"{count} parts-list rows across {len(result['pages'])} pages")
    for page in result["pages"]:
        for i, bom in enumerate(page["boms"], 1):
            st.subheader(f"Page {page['page']} / Table {i}")
            st.dataframe(bom["rows"], hide_index=True)
    st.download_button("Download JSON", json.dumps(result, indent=2),
                       Path(upload.name).stem+".json", "application/json")
