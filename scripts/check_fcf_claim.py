"""Check a model's structured FCF claim against a local statement input."""
import argparse
from decimal import Decimal
import json
from pathlib import Path
import re
import sys

if __package__:
    from .fcf import FIELDS, calculate, read_document
else:
    from fcf import FIELDS, calculate, read_document

RESULT_DECIMAL = re.compile(r"-?(?:0|[1-9][0-9]{0,18})(?:\.[0-9]{1,8})?\Z")
CLAIM_KEYS = ("metric", "definition", "status", "result", "statement", "missing_fields")
STATEMENT_KEYS = ("issuer", "period_start", "period_end", "currency", "unit", "source")


def validate_claim(document, claim):
    reference = calculate(document)
    if not isinstance(claim, dict) or set(claim) != set(CLAIM_KEYS):
        raise ValueError("Claim must be an object with exactly: " + ", ".join(CLAIM_KEYS))
    for field in ("metric", "definition", "status"):
        if not isinstance(claim[field], str):
            raise ValueError(f"Claim {field} must be a string")
    statement = claim["statement"]
    if (not isinstance(statement, dict) or set(statement) != set(STATEMENT_KEYS) or
            any(not isinstance(v, str) or not v.strip() for v in statement.values())):
        raise ValueError("Claim statement must contain non-empty strings for: " +
                         ", ".join(STATEMENT_KEYS))
    claimed_value = claim["result"]
    if claimed_value is not None and (
            not isinstance(claimed_value, str) or not RESULT_DECIMAL.fullmatch(claimed_value)):
        raise ValueError("Claim result must be a decimal string or null")
    claimed_missing = claim["missing_fields"]
    if (not isinstance(claimed_missing, list) or
            any(not isinstance(x, str) or x not in FIELDS for x in claimed_missing) or
            len(set(claimed_missing)) != len(claimed_missing)):
        raise ValueError("Claim missing_fields must be a list of unique input field names")

    mismatches = []

    def compare(field, expected, actual, matches=None):
        if not (expected == actual if matches is None else matches):
            mismatches.append({"field": field, "expected": expected, "claimed": actual})

    for field in ("metric", "definition", "status"):
        compare(field, reference[field], claim[field])
    for key in STATEMENT_KEYS:
        compare(f"statement.{key}", reference["statement"][key], statement[key])
    expected_value = reference["result"]
    same_value = ((claimed_value is None and expected_value is None) or
                  (claimed_value is not None and expected_value is not None and
                   Decimal(claimed_value) == Decimal(expected_value)))
    compare("result", expected_value, claimed_value, same_value)
    compare("missing_fields", reference["missing_fields"], claimed_missing,
            set(reference["missing_fields"]) == set(claimed_missing))
    return {
        "status": "mismatch" if mismatches else "match",
        "scope": "structured claim compared with supplied input, not a fact-check of the filing",
        "mismatches": mismatches,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("statement", type=Path, help="Local statement JSON")
    parser.add_argument("claim", type=Path, help="Local structured claim JSON")
    args = parser.parse_args(argv)
    try:
        result = validate_claim(read_document(args.statement), read_document(args.claim))
    except (OSError, ValueError, RecursionError) as error:
        print(f"Invalid input: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["status"] == "match" else 1


if __name__ == "__main__":
    raise SystemExit(main())
