from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import unittest

from scripts.check_fcf_claim import validate_claim

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "examples" / "fcf"


def fixture(name):
    return json.loads((FIXTURES / (name + ".json")).read_text(encoding="utf-8"))


class ClaimTests(unittest.TestCase):
    def cli(self, statement, claim):
        return subprocess.run([sys.executable, "-B", str(ROOT / "scripts" / "check_fcf_claim.py"),
                               str(FIXTURES / (statement + ".json")),
                               str(FIXTURES / (claim + ".json"))],
                              cwd=ROOT, text=True, capture_output=True, check=False)

    def test_cli_matching_claim(self):
        out = self.cli("complete", "claim-match")
        self.assertEqual(out.returncode, 0)
        self.assertEqual(json.loads(out.stdout)["status"], "match")

    def test_cli_same_number_wrong_period(self):
        out = self.cli("complete", "claim-wrong-period")
        self.assertEqual(out.returncode, 1)
        self.assertEqual([item["field"] for item in json.loads(out.stdout)["mismatches"]],
                         ["statement.period_end"])

    def test_cli_invented_result_is_rejected_when_capex_is_missing(self):
        out = self.cli("missing-capex", "claim-invented-fcf")
        self.assertEqual(out.returncode, 1)
        self.assertEqual([item["field"] for item in json.loads(out.stdout)["mismatches"]],
                         ["status", "result", "missing_fields"])

    def test_wrong_units_and_currency_are_flagged_even_if_numbers_match(self):
        claim = fixture("claim-match")
        for key, wrong in [("currency", "THB"), ("unit", "ones"), ("source", "unverified"),
                           ("issuer", "Another Example")]:
            with self.subTest(key=key):
                altered = deepcopy(claim)
                altered["statement"][key] = wrong
                result = validate_claim(fixture("complete"), altered)
                self.assertEqual([m["field"] for m in result["mismatches"]], [f"statement.{key}"])

    def test_result_uses_exact_decimal_value_not_rounding_or_string_shape(self):
        claim = fixture("claim-match")
        for value, status in [("80.2500", "match"), ("80.25000001", "mismatch")]:
            with self.subTest(value=value):
                claim["result"] = value
                self.assertEqual(validate_claim(fixture("complete"), claim)["status"], status)

    def test_missing_claim_can_match_without_fabricating_zero(self):
        claim = fixture("claim-invented-fcf")
        claim.update(status="insufficient_data", result=None, missing_fields=["cash_capital_expenditure"])
        self.assertEqual(validate_claim(fixture("missing-capex"), claim)["status"], "match")
        claim["result"] = "0"
        self.assertEqual(validate_claim(fixture("missing-capex"), claim)["status"], "mismatch")

    def test_sum_of_two_supported_amounts_can_require_19_digits(self):
        statement = fixture("complete")
        statement["cash_flow"] = {"operating_cash_flow": "-999999999999999999",
                                  "cash_capital_expenditure": "999999999999999999"}
        claim = fixture("claim-match")
        claim["result"] = "-1999999999999999998"
        self.assertEqual(validate_claim(statement, claim)["status"], "match")

    def test_incomplete_context_is_invalid(self):
        claim = fixture("claim-match")
        del claim["statement"]["currency"]
        with self.assertRaisesRegex(ValueError, "statement"):
            validate_claim(fixture("complete"), claim)

    def test_types_and_unknown_missing_fields_are_rejected(self):
        for key, value in [("result", 80.25), ("missing_fields", ["unknown"]),
                           ("missing_fields", [{"field": "operating_cash_flow"}])]:
            with self.subTest(key=key, value=value):
                claim = fixture("claim-match")
                claim[key] = value
                with self.assertRaises(ValueError):
                    validate_claim(fixture("complete"), claim)
