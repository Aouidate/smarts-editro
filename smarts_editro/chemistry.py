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


def render_png(mol: Chem.Mol, size: tuple[int, int] = (450, 280)) -> bytes:
    image = Draw.MolToImage(mol, size=size)
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def atom_diagnostics(mol: Chem.Mol) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for atom in mol.GetAtoms():
        try:
            explicit_valence = atom.GetValence(Chem.ValenceType.EXPLICIT)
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
            }
        )
    return rows
