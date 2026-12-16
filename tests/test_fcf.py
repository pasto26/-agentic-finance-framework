"""Check the calculation and the actual command-line interface."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from scripts.fcf import calculate

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples" / "fcf"
SCRIPT = ROOT / "scripts" / "fcf.py"


class FCFTests(unittest.TestCase):
    def setUp(self):
        self.input = json.loads((EXAMPLES / "complete.json").read_text(encoding="utf-8"))

    def cli(self, path):
        return subprocess.run([sys.executable, "-B", str(SCRIPT), str(path)], cwd=ROOT,
                              text=True, capture_output=True, check=False)

    def test_actual_cli_returns_exact_expected_result_and_provenance(self):
        output = self.cli(EXAMPLES / "complete.json")
        self.assertEqual(output.returncode, 0)
        result = json.loads(output.stdout)
        self.assertEqual(result["status"], "computed")
        self.assertEqual(result["result"], "80.25")
        self.assertEqual(result["statement"], self.input["statement"])

    def test_actual_cli_missing_capex_has_null_not_an_invented_number(self):
        output = self.cli(EXAMPLES / "missing-capex.json")
        self.assertEqual(output.returncode, 1)
        result = json.loads(output.stdout)
        self.assertEqual(result["status"], "insufficient_data")
        self.assertIsNone(result["result"])
        self.assertEqual(result["missing_fields"], ["cash_capital_expenditure"])

    def test_zero_capex_is_valid(self):
        self.input["cash_flow"]["cash_capital_expenditure"] = "0.00"
        result = calculate(self.input)
        self.assertEqual(result["status"], "computed")
        self.assertEqual(result["result"], "120.50")

    def test_negative_fcf_is_not_suppressed(self):
        self.input["cash_flow"]["operating_cash_flow"] = "-2.75"
        self.assertEqual(calculate(self.input)["result"], "-43.00")

    def test_negative_capex_requires_explicit_normalization(self):
        self.input["cash_flow"]["cash_capital_expenditure"] = "-40.25"
        with self.assertRaisesRegex(ValueError, "non-negative"):
            calculate(self.input)

    def test_unknown_both_fields_remains_insufficient(self):
        self.input["cash_flow"] = {"operating_cash_flow": None}
        result = calculate(self.input)
        self.assertIsNone(result["result"])
        self.assertEqual(len(result["missing_fields"]), 2)

    def test_bad_amounts_are_rejected_not_treated_as_missing(self):
        for supplied in (1.1, True, "1e3", "1,000", "NaN", "0.000000001"):
            with self.subTest(supplied=supplied):
                data = deepcopy(self.input)
                data["cash_flow"]["operating_cash_flow"] = supplied
                with self.assertRaisesRegex(ValueError, "decimal string"):
                    calculate(data)

    def test_bad_period_and_unlabeled_currency_are_rejected(self):
        for field, value in (("period_start", "2025-02-30"),
                             ("period_end", "2024-12-31"),
                             ("currency", "usd"), ("unit", "dollars"),
                             ("source", "")):
            with self.subTest(field=field):
                data = deepcopy(self.input)
                data["statement"][field] = value
                with self.assertRaises(ValueError):
                    calculate(data)

    def test_cli_invalid_json_never_outputs_a_metric(self):
        for text in ('{"x":0,"x":1}', '{"x":Infinity}', '[]'):
            with self.subTest(text=text), tempfile.TemporaryDirectory() as temp:
                bad = Path(temp) / "invalid.json"
                bad.write_text(text, encoding="utf-8")
                result = self.cli(bad)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertIn("Invalid input", result.stderr)


if __name__ == "__main__":
    unittest.main()
