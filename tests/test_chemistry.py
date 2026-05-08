import unittest

from smarts_editro.chemistry import atom_diagnostics, parse_query, to_smarts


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
            },
        )

    def test_extracted_smarts_non_empty(self):
        result = parse_query("CCO", "SMILES")
        smarts = to_smarts(result.mol)
        self.assertTrue(smarts)


if __name__ == "__main__":
    unittest.main()
