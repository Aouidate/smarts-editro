import unittest

from smarts_editro.chemistry import (
    atom_diagnostics,
    build_atom_query_smarts,
    parse_query,
    replace_atom_query,
    to_smarts,
)


class ChemistryHelpersTest(unittest.TestCase):
    def test_parse_valid_smarts(self):
        result = parse_query("[#6]-[#8]", "SMARTS")
        self.assertIsNone(result.error)
        self.assertIsNotNone(result.mol)

    def test_parse_invalid_smarts(self):
        result = parse_query("[#6", "SMARTS")
        self.assertIsNotNone(result.error)
        self.assertIsNone(result.mol)

    def test_diagnostics_has_required_columns(self):
        result = parse_query("CCO", "SMILES")
        self.assertIsNone(result.error)
        rows = atom_diagnostics(result.mol)
        self.assertGreater(len(rows), 0)
        self.assertSetEqual(
            set(rows[0].keys()),
            {
                "atom_index",
                "symbol",
                "degree",
                "explicit_valence",
                "implicit_hydrogens",
                "formal_charge",
                "aromatic",
                "atom_smarts",
            },
        )

    def test_extracted_smarts_non_empty(self):
        result = parse_query("CCO", "SMILES")
        smarts = to_smarts(result.mol)
        self.assertTrue(smarts)

    def test_build_atom_query_smarts(self):
        self.assertEqual(build_atom_query_smarts(6, chiral=True, hydrogen_count=1), "[#6@;H1]")

    def test_replace_atom_query(self):
        base = parse_query("[#6]-[#8]", "SMARTS")
        replacement = build_atom_query_smarts(6, chiral=True, hydrogen_count=1)
        updated = replace_atom_query(base.mol, 0, replacement)
        self.assertIsNone(updated.error)
        smarts = to_smarts(updated.mol)
        self.assertIn("#6", smarts)


if __name__ == "__main__":
    unittest.main()
