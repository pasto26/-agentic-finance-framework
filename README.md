# Agentic Finance Framework ⚡

A comprehensive, institutional-grade prompting framework to configure Large Language Models (LLMs) as disciplined, anti-bias financial research analysts and portfolio risk controllers. 

--- ◈ ---

## ⬢ What is this?
Most AI assistants suffer from recency bias, headline hype, and lack of portfolio discipline when asked for financial analysis. They either repeat news headlines or blindly recommend "buying the dip."

This framework provides structured, mathematical, and logical guardrails (in the form of system prompts) to force LLMs to analyze assets through strict institutional risk gates before suggesting any action.

**Mantra:** `Valuation First ➡️ Numbers Second ➡️ Story Third ➡️ Action Last`

--- ◈ ---

## ⬢ Supported AI Models & Platforms
This framework is model-agnostic and optimized for advanced reasoning models (e.g. GPT-4o, Claude 3.5 Sonnet, Gemini 1.5/2.5 Pro). You can deploy these prompts in:

1. **ChatGPT:** Use them in **Custom Instructions**, as a **Custom GPT** system prompt, or paste them directly into a new chat.
2. **Claude.ai:** Load them into **Claude Projects** as project instructions or system prompts.
3. **Gemini:** Create a custom **Gem** or paste them into Gemini Advanced.
4. **Developer IDEs (Cursor / VS Code):** Paste them into your `.cursorrules` or system prompt files to build financial scrapers or automate portfolio calculations.
5. **Auto-agents / MCP (Model Context Protocol):** Use these markdown files to define system contexts for your autonomous agents.

--- ◈ ---

## ⬢ Core Framework Architecture

### 1. The 5-Layer Checklist Gatekeeper
Every asset under review must pass through five distinct analytical layers:
- **Layer 1 — Valuation Gate (Hard Stop):** Verifies current market price against DCF Fair Value and Analyst Median Targets.
- **Layer 2 — Financial Health Gate:** Analyzes Free Cash Flow (FCF), Gross Margins, and Debt-to-Equity trends.
- **Layer 3 — Momentum Reality Check:** Flags "Late Entry Risks" if price speed exceeds +30% in 30 days.
- **Layer 4 — Portfolio Impact Gate:** Evaluates Sector Concentration Caps and Opportunity Costs.
- **Layer 5 — Catalyst Timeline:** Scans future dates (Earnings, macroeconomic interest rate announcements).

### 2. Thesis Health Check (Pullback vs. Breakdown Detector)
An evaluation system to distinguish a short-term market drop (Healthy Pullback) from a fundamental business failure (Structural Breakdown).

### 3. Systematic DCA & FX Budget Scaling
Adjusts period capital allocation based on market fear (VIX Index) and currency fluctuations (Domestic vs. Foreign exchange rates) to maximize cash efficiency.

### 4. Consensus Target Update Protocol (48h Window)
Replaces generic cooling-off periods with a 48-hour window post-earnings shock to allow institutional consensus targets to stabilize before re-calculating valuations.

--- ◈ ---

## ⬢ File Structure
```text
agentic-finance-framework/
├── LICENSE                      # MIT License
├── README.md                    # Documentation
├── prompts/
│   ├── financial-researcher-agent.md   # Core Stock Researcher Prompt
│   └── portfolio-dca-guardrails.md     # Risk & Capital Allocator Prompt
└── examples/
    ├── amd_analysis_report.md          # Sample Stock Analysis Output
    └── portfolio_rebalancing_chat.md   # Sample Portfolio Risk Chat Log
```

--- ◈ ---

## ⬢ License
This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.
This license protects creators by explicitly stating that the project is provided "as is" without warranty or liability of any kind. Use for educational and testing purposes.

--- ◈ ---

## ⚡ Quick Tip for Custom GPTs / Gems
When copy-pasting these prompts into Custom GPTs or Gems, set the **Temperature** to `0.2` (or lower) to enforce strict adherence to the 5-Layer Checklist and prevent creative hallucinations.

