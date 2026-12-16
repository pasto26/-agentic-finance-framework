# Sample research note: cash flow with a missing input

This is a fictional example of the research format. The historical filename is retained to keep existing links working; the example is not about AMD or any real company.

## Verified calculation for the example

The input labels the fictional company's statement as FY 2025, in millions of USD. The supplied operating cash flow is 120.50 and the cash capital expenditure is 40.25, expressed as a positive amount spent.

The local example script returns **80.25 million USD** under the definition **operating cash flow minus cash capital expenditure**. This is a calculated example, not an issuer-reported figure. See [complete input](fcf/complete.json).

## If CapEx is not supplied

Using the [missing-input fixture](fcf/missing-capex.json), the script returns **insufficient data** and a null result. The research note should say:

> Operating cash flow is supplied, but cash capital expenditure is missing. Free cash flow cannot be calculated for this period. Missing CapEx is not evidence of zero spending.

## What the result does not establish

One period of calculated cash flow does not establish a trend, valuation, or investment recommendation. A second comparable period and the relevant filings would let a reviewer investigate what changed. The example does not include price, consensus, positions or portfolio limits.
