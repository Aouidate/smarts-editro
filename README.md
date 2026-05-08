# smarts-editro

`smarts-editro` is an open-source starter prototype for interactive SMARTS/molecule editing and validation.

## What this first version includes

- Streamlit app shell (`app.py`)
- RDKit chemistry backend
- Core workflow with side-by-side **original** and **modified** input
- Input as SMARTS or SMILES (usable fallback while visual drawer is not embedded yet)
- SMARTS parsing + structure rendering for valid input
- Optional atom query labels directly on rendered structures for SMARTS mode
- Clear validation feedback for invalid SMARTS/SMILES
- Extracted SMARTS and SMILES panels
- Atom diagnostics table with:
  - atom index
  - symbol
  - degree
  - explicit valence
  - implicit hydrogens
  - formal charge
  - aromatic flag
- atom-level SMARTS query editor to update constraints (atomic number, H count, degree, valence, charge, aromatic/aliphatic, chirality) and regenerate modified SMARTS
- Small editor abstraction (`smarts_editro/editor_bridge.py`) where a future Ketcher/JSME payload can plug in

## Project layout

- `app.py` - Streamlit app entrypoint
- `smarts_editro/chemistry.py` - parsing, rendering, extraction, diagnostics helpers
- `smarts_editro/editor_bridge.py` - future visual editor integration scaffold
- `requirements.txt` - runtime dependencies

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
streamlit run app.py
```

Open the local URL printed by Streamlit (usually `http://localhost:8501`).

## Current limitation (first-pass prototype)

A full browser-based drawing widget (Ketcher/JSME) is not embedded yet.
This version scaffolds that integration and provides a complete text/query-based SMARTS+SMILES workflow in the meantime.
