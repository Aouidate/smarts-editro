from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO
from typing import Any

from rdkit import Chem
from rdkit.Chem import Draw


@dataclass
class ParseResult:
    mol: Chem.Mol | None
    error: str | None


def parse_query(text: str, input_mode: str) -> ParseResult:
    value = (text or "").strip()
    if not value:
        return ParseResult(mol=None, error="Please provide a SMARTS or SMILES value.")

    if input_mode == "SMARTS":
        mol = Chem.MolFromSmarts(value)
        if mol is None:
            return ParseResult(mol=None, error="Invalid SMARTS. Check bracket/bond syntax and try again.")
        return ParseResult(mol=mol, error=None)

    if input_mode == "SMILES":
        mol = Chem.MolFromSmiles(value)
        if mol is None:
            return ParseResult(mol=None, error="Invalid SMILES. Unable to parse molecule.")
        return ParseResult(mol=mol, error=None)

    return ParseResult(mol=None, error=f"Unsupported input mode: {input_mode}")


def to_smarts(mol: Chem.Mol) -> str:
    return Chem.MolToSmarts(mol)


def to_smiles(mol: Chem.Mol) -> str:
    return Chem.MolToSmiles(mol)


def atom_smarts(mol: Chem.Mol, atom_index: int) -> str:
    return Chem.MolFragmentToSmarts(mol, atomsToUse=[atom_index])


def render_png(
    mol: Chem.Mol, size: tuple[int, int] = (450, 280), show_atom_query_labels: bool = False
) -> bytes:
    options = Draw.MolDrawOptions()
    if show_atom_query_labels:
        options.addAtomIndices = True
        for atom in mol.GetAtoms():
            options.atomLabels[atom.GetIdx()] = f"{atom.GetIdx()}:{atom_smarts(mol, atom.GetIdx())}"
    image = Draw.MolToImage(mol, size=size, options=options)
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def atom_diagnostics(mol: Chem.Mol) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for atom in mol.GetAtoms():
        try:
            explicit_valence = atom.GetExplicitValence()
        except Exception:
            explicit_valence = -1

        rows.append(
            {
                "atom_index": atom.GetIdx(),
                "symbol": atom.GetSymbol(),
                "degree": atom.GetDegree(),
                "explicit_valence": explicit_valence,
                "implicit_hydrogens": atom.GetNumImplicitHs(),
                "formal_charge": atom.GetFormalCharge(),
                "aromatic": atom.GetIsAromatic(),
                "atom_smarts": atom_smarts(mol, atom.GetIdx()),
            }
        )
    return rows


def build_atom_query_smarts(
    atomic_number: int,
    aromatic_mode: str = "either",
    chiral: bool = False,
    hydrogen_count: int | None = None,
    degree: int | None = None,
    valence: int | None = None,
    formal_charge: int | None = None,
) -> str:
    parts = [f"#{atomic_number}"]
    if chiral:
        parts.append("@")
    if aromatic_mode == "aromatic":
        parts.append(";a")
    elif aromatic_mode == "aliphatic":
        parts.append(";A")
    if hydrogen_count is not None:
        parts.append(f";H{hydrogen_count}")
    if degree is not None:
        parts.append(f";D{degree}")
    if valence is not None:
        parts.append(f";v{valence}")
    if formal_charge is not None and formal_charge != 0:
        sign = "+" if formal_charge > 0 else "-"
        parts.append(f";{sign}{abs(formal_charge)}")
    return "[" + "".join(parts) + "]"


def replace_atom_query(mol: Chem.Mol, atom_index: int, replacement_atom_smarts: str) -> ParseResult:
    replacement = Chem.MolFromSmarts(replacement_atom_smarts)
    if replacement is None or replacement.GetNumAtoms() != 1:
        return ParseResult(mol=None, error="Invalid replacement atom SMARTS.")

    editable = Chem.RWMol(mol)
    editable.ReplaceAtom(atom_index, replacement.GetAtomWithIdx(0), preserveProps=False)
    updated = editable.GetMol()
    smarts = Chem.MolToSmarts(updated)
    reparsed = Chem.MolFromSmarts(smarts)
    if reparsed is None:
        return ParseResult(mol=None, error="Updated SMARTS became invalid after atom replacement.")
    return ParseResult(mol=reparsed, error=None)
