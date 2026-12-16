# Agentic Finance Framework

A research checklist for U.S. stocks, with offline Python scripts that calculate free cash flow (FCF) and check an AI response against the supplied figures.

The checklist is designed around SEC filings. The scripts do not fetch filings, quotes, or market data. The examples use fictional figures, and the workflow has not been tested with non-SEC disclosures.

Use the filing for facts, Python for arithmetic, and the model to explain the result. A matching answer means it agrees with the supplied figures, not that the source has been verified.

## Start here: reproduce one calculation

Requires Python 3.10 or newer. No third-party packages, broker account, API key, or network connection.

```sh
python -B scripts/fcf.py examples/fcf/complete.json
python -B -m unittest discover -s tests -v
```

On Windows, use `py` instead of `python` if that is how Python is installed.

The fictional company reports USD 120.50 million in operating cash flow and USD 40.25 million in **cash capital expenditure, expressed as a positive amount spent**. The script calculates free cash flow of **USD 80.25 million** and returns the definition, period, currency, units, source label, and inputs. If your filing shows the CapEx line as a negative cash outflow, convert that line to a positive spending amount when preparing the input. Do not invert the sign of operating cash flow.

```sh
python -B scripts/fcf.py examples/fcf/missing-capex.json
```

This example emits `status: insufficient_data`, `result: null`, and lists the missing CapEx field. It does not substitute zero. An explicit zero value is valid.

| Exit code | Meaning |
|---|---|
| 0 | The metric was computed. |
| 1 | One or more required amounts are missing; the result is null. |
| 2 | Input is invalid or the file could not be read. |

Prepare both amounts from the same issuer, period, currency, and units. The script carries the supplied source label forward; it does not fetch or independently validate filings. This example uses one definition of free cash flow: operating cash flow less cash CapEx. It does not calculate risk, valuation, or a buy/sell signal.

## Use the result with a model

1. Record the filing or other source, its date, and its reporting units. Keep reported, estimated, and calculated figures separate.
2. Run the computation before asking a model to interpret it.
3. Give the model the output JSON and the evidence it needs to discuss it. Ask it to cite the source, explain the period and units, and state anything missing. If the result is `null`, it should say the data is insufficient rather than supplying a figure.
4. Treat the conclusion as conditional. A single FCF value does not establish a fair price, a healthy investment thesis, or a portfolio action.

## Check a model's FCF answer

Ask the model to return only the fields in [the claim example](examples/fcf/claim-match.json). The model summarizes the computed result; it should not recompute or silently change it. Save that JSON locally, then compare it with the original statement input:

```sh
python -B scripts/check_fcf_claim.py examples/fcf/complete.json examples/fcf/claim-match.json
python -B scripts/check_fcf_claim.py examples/fcf/complete.json examples/fcf/claim-wrong-period.json
python -B scripts/check_fcf_claim.py examples/fcf/missing-capex.json examples/fcf/claim-invented-fcf.json
```

The first command matches. The second rejects the wrong period even though the number is unchanged. The third rejects a fabricated result when a required input is missing. The validator checks the metric definition, exact numeric value, data status, missing inputs, and statement context. Exit codes: 0 matches, 1 mismatch, 2 invalid input. This does not fact-check the original filing or validate narrative claims in free-form prose.

## Research Checklist and prompts

- **Stock research:** `prompts/financial-researcher-agent.md` covers valuation, financial health, price behavior, portfolio context, and catalysts, without universal pass/fail thresholds.
- **Portfolio and DCA:** `prompts/portfolio-dca-guardrails.md` compares user-supplied contribution scenarios without default allocation thresholds or trade instructions.
- **Illustrative outputs:** `examples/amd_analysis_report.md` and `examples/portfolio_rebalancing_chat.md` use fictional inputs, not current market evidence or recommendations. Historical filenames are retained for link compatibility.

The prompts can be used as instructions in a chat or agent that accepts them. Model behavior varies; use source checks and known-answer examples instead of relying on generation settings to prevent fabricated numbers.

## License

The existing project uses the [MIT License](LICENSE).
