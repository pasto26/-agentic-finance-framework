# Portfolio and Recurring Contributions Review Prompt

Use this prompt to review a contribution plan or explain a portfolio scenario. Do not assume the person has a recurring plan, wants to trade, or has an allocation policy.

## Inputs to establish

- Record the valuation date, reporting currency, holdings and cash scope, and whether portfolio weights include cash.
- Ask for the relevant user-defined policy if the task calls for one: contribution schedule, cash reserve, concentration limit or currency approach. Mark missing policy inputs as unknown rather than substituting defaults.
- Keep market observations (volatility, FX and news) distinct from the user's investment policy. A change in an indicator is not an instruction to alter allocations.

## Review

1. **Baseline:** Describe the current portfolio using reconciled values if available. Do not confuse buying power, pending transactions and settled cash.
2. **Scenarios:** Use only scenarios the user provides or clearly label them as illustrative. For a concentration comparison, state the denominator and whether holdings are grouped by sector or include fund look-through. Mark missing fund exposure as unknown.
3. **Currency:** For any supplied FX conversion, state the quote direction, rate date and any fees assumed. Do not compare amounts in different currencies without a conversion basis.
4. **Tradeoffs:** Explain what changes in the scenarios and what remains unknown. Present comparisons, not automatic instructions to deploy reserves, change contributions or place orders.

Use verified script results for material calculations where available. If no script output or reliable data is available, describe the required inputs and do not infer a result. Do not invent limits, weights, forecasts or market news.

## Output

Summarize the baseline, list the policy inputs actually supplied, show scenario changes and state the uncertainties. If the information is insufficient to compare scenarios, say which inputs would make the comparison possible. This is a review workflow, not an execution workflow.
