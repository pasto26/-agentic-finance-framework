"""Compute CFO minus cash capital expenditure from one local JSON file."""
import argparse
from datetime import date
from decimal import Decimal, localcontext
import json
from pathlib import Path
import re
import sys

FIELDS = ("operating_cash_flow", "cash_capital_expenditure")
MAX_BYTES = 64 * 1024
DECIMAL_STRING = re.compile(r"-?(?:0|[1-9][0-9]{0,17})(?:\.[0-9]{1,8})?\Z")
ISO_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}\Z")


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON field: {key}")
        result[key] = value
    return result


def _nonfinite(value):
    raise ValueError(f"Unsupported JSON constant: {value}")


def _text(statement, key):
    value = statement.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"statement.{key} must be a non-empty string")
    return value.strip()


def _date(text, field):
    if not ISO_DATE.fullmatch(text):
        raise ValueError(f"statement.{field} must use YYYY-MM-DD")
    try:
        return date.fromisoformat(text)
    except ValueError as error:
        raise ValueError(f"statement.{field} must be a valid calendar date") from error


def _amount(cash_flow, key):
    raw = cash_flow.get(key)
    if raw is None:  # Missing and null are both unavailable, not zero.
        return None
    if not isinstance(raw, str) or not DECIMAL_STRING.fullmatch(raw):
        raise ValueError(f"cash_flow.{key} must be a decimal string without commas")
    amount = Decimal(raw)
    if key == "cash_capital_expenditure" and amount < 0:
        raise ValueError("cash_capital_expenditure must be the non-negative amount spent")
    return amount


def _display(amount):
    if amount is None:
        return None
    return format(amount if amount else abs(amount), "f")


def calculate(document):
    if not isinstance(document, dict):
        raise ValueError("The input must be a JSON object")
    statement = document.get("statement")
    cash_flow = document.get("cash_flow")
    if not isinstance(statement, dict) or not isinstance(cash_flow, dict):
        raise ValueError("statement and cash_flow must both be JSON objects")

    data = {field: _text(statement, field) for field in
            ("issuer", "period_start", "period_end", "currency", "unit", "source")}
    start = _date(data["period_start"], "period_start")
    end = _date(data["period_end"], "period_end")
    if start > end:
        raise ValueError("period_start must not be after period_end")
    if not re.fullmatch(r"[A-Z]{3}", data["currency"]):
        raise ValueError("currency must be a three-letter uppercase code")
    if data["unit"] not in {"ones", "thousands", "millions", "billions"}:
        raise ValueError("unit must be ones, thousands, millions, or billions")

    inputs = {field: _amount(cash_flow, field) for field in FIELDS}
    missing = [field for field, amount in inputs.items() if amount is None]
    with localcontext() as ctx:
        ctx.prec = 40
        value = None if missing else inputs[FIELDS[0]] - inputs[FIELDS[1]]

    return {
        "status": "insufficient_data" if missing else "computed",
        "metric": "free_cash_flow",
        "definition": "operating_cash_flow - cash_capital_expenditure",
        "statement": data,
        "inputs": {key: _display(amount) for key, amount in inputs.items()},
        "result": _display(value),
        "missing_fields": missing,
    }


def read_document(path):
    """Read a bounded local UTF-8 JSON document and reject ambiguous keys."""
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("Input exceeds 64 KiB")
    return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=_object,
                      parse_constant=_nonfinite)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, help="Local UTF-8 statement JSON (up to 64 KiB).")
    args = parser.parse_args(argv)
    try:
        doc = read_document(args.file)
        output = calculate(doc)
    except (OSError, ValueError, RecursionError) as error:
        print(f"Invalid input: {error}", file=sys.stderr)
        return 2

    print(json.dumps(output, ensure_ascii=True, indent=2))
    return 0 if output["status"] == "computed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
