from __future__ import annotations

import streamlit as st

from smarts_editro.chemistry import (
    atom_diagnostics,
    build_atom_query_smarts,
    parse_query,
    render_png,
    replace_atom_query,
    to_smarts,
    to_smiles,
)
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
show_query_labels = st.toggle("Show atom query labels on structure", value=True)

col1, col2 = st.columns(2)
with col1:
    original_text = st.text_area("Original query/molecule", value="[#6]-[#8]", height=130)
with col2:
    modified_text = st.text_area("Modified query/molecule", value="[#6]=[#8]", height=130)

original = parse_query(original_text, input_mode)
modified_text_state = modified_text
modified = parse_query(modified_text_state, input_mode)

if input_mode == "SMARTS" and modified.mol is not None:
    with st.expander("Interactive atom query editor", expanded=True):
        atom_count = modified.mol.GetNumAtoms()
        selected_atom_idx = st.number_input(
            "Atom index to edit",
            min_value=0,
            max_value=max(0, atom_count - 1),
            value=0,
            step=1,
        )

        c1, c2, c3 = st.columns(3)
        with c1:
            atomic_number = st.number_input("Atomic number", min_value=1, max_value=118, value=6, step=1)
            aromatic_mode = st.selectbox("Aromatic mode", options=["either", "aromatic", "aliphatic"], index=0)
            chiral = st.checkbox("Chiral (@)", value=False)
        with c2:
            use_h_count = st.checkbox("Set H count", value=False)
            hydrogen_count = st.number_input("H count", min_value=0, max_value=8, value=1, step=1, disabled=not use_h_count)
            use_degree = st.checkbox("Set degree (D)", value=False)
            degree = st.number_input("Degree", min_value=0, max_value=8, value=1, step=1, disabled=not use_degree)
        with c3:
            use_valence = st.checkbox("Set valence (v)", value=False)
            valence = st.number_input("Valence", min_value=0, max_value=8, value=4, step=1, disabled=not use_valence)
            use_charge = st.checkbox("Set formal charge", value=False)
            formal_charge = st.number_input(
                "Formal charge", min_value=-4, max_value=4, value=0, step=1, disabled=not use_charge
            )

        replacement = build_atom_query_smarts(
            atomic_number=int(atomic_number),
            aromatic_mode=aromatic_mode,
            chiral=chiral,
            hydrogen_count=int(hydrogen_count) if use_h_count else None,
            degree=int(degree) if use_degree else None,
            valence=int(valence) if use_valence else None,
            formal_charge=int(formal_charge) if use_charge else None,
        )
        st.code(replacement, language="text")

        if st.button("Apply atom query change to modified SMARTS"):
            updated = replace_atom_query(modified.mol, int(selected_atom_idx), replacement)
            if updated.error:
                st.error(updated.error)
            else:
                modified_text_state = to_smarts(updated.mol)
                st.success("Applied atom query update.")
                st.text_area("Updated modified SMARTS (copy/paste)", value=modified_text_state, height=90)
                modified = parse_query(modified_text_state, "SMARTS")

input_tab, extraction_tab, diagnostics_tab = st.tabs(["Input & Visual", "Extracted SMARTS/SMILES", "Diagnostics"])

with input_tab:
    left, right = st.columns(2)

    with left:
        st.subheader("Original")
        if original.error:
            st.error(original.error)
        else:
            st.image(
                render_png(original.mol, show_atom_query_labels=show_query_labels and input_mode == "SMARTS"),
                caption="Parsed structure",
                use_container_width=False,
            )
            st.success("Valid input")

    with right:
        st.subheader("Modified")
        if modified.error:
            st.error(modified.error)
        else:
            st.image(
                render_png(modified.mol, show_atom_query_labels=show_query_labels and input_mode == "SMARTS"),
                caption="Parsed structure",
                use_container_width=False,
            )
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
