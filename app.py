from __future__ import annotations

import streamlit as st

from smarts_editro.chemistry import atom_diagnostics, parse_query, render_png, to_smarts, to_smiles
from smarts_editro.editor_bridge import EditorBridge


st.set_page_config(page_title="SMARTS Editro Prototype", layout="wide")
st.title("SMARTS Editro: Streamlit + RDKit starter")

st.caption(
    "Initial open-source prototype. Visual drawing integration is scaffolded; "
    "text-based SMARTS/SMILES editing is fully usable in this first version."
)

bridge = EditorBridge()
with st.expander("Visual editor integration scaffold", expanded=False):
    if bridge.available():
        payload = bridge.get_payload()
        st.success("Editor payload available.")
        st.write(payload)
    else:
        st.info(
            "No embedded chemical drawer is wired yet. "
            "A future Ketcher/JSME component can provide structure payloads to this bridge."
        )

input_mode = st.radio("Input type", ["SMARTS", "SMILES"], horizontal=True)

col1, col2 = st.columns(2)
with col1:
    original_text = st.text_area("Original query/molecule", value="[#6]-[#8]", height=130)
with col2:
    modified_text = st.text_area("Modified query/molecule", value="[#6]=[#8]", height=130)

original = parse_query(original_text, input_mode)
modified = parse_query(modified_text, input_mode)

input_tab, extraction_tab, diagnostics_tab = st.tabs(["Input & Visual", "Extracted SMARTS/SMILES", "Diagnostics"])

with input_tab:
    left, right = st.columns(2)

    with left:
        st.subheader("Original")
        if original.error:
            st.error(original.error)
        else:
            st.image(render_png(original.mol), caption="Parsed structure", use_container_width=False)
            st.success("Valid input")

    with right:
        st.subheader("Modified")
        if modified.error:
            st.error(modified.error)
        else:
            st.image(render_png(modified.mol), caption="Parsed structure", use_container_width=False)
            st.success("Valid input")

with extraction_tab:
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Original extracted")
        if original.error:
            st.warning("No extraction available until input is valid.")
        else:
            st.code(to_smarts(original.mol), language="text")
            st.text(f"SMILES: {to_smiles(original.mol)}")

    with c2:
        st.subheader("Modified extracted")
        if modified.error:
            st.warning("No extraction available until input is valid.")
        else:
            st.code(to_smarts(modified.mol), language="text")
            st.text(f"SMILES: {to_smiles(modified.mol)}")

with diagnostics_tab:
    st.subheader("Atom diagnostics")
    if modified.error:
        st.warning("Diagnostics are shown for the modified structure once parsing succeeds.")
    else:
        st.dataframe(atom_diagnostics(modified.mol), use_container_width=True)
