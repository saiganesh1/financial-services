# US Equity Research Workspace Guidelines

## Data Sourcing Policy

- Use **Google Search** (and browsing public primary sources found via search, such as `sec.gov` filings, official investor relations pages, and earnings releases) as the primary external data source.
- Use the **browser subagent on Yahoo Finance** (`https://finance.yahoo.com/quote/<TICKER>/` — plus `Statistics`, `Financials`, `Analysis`, `News` tabs as needed) to **spot-check and verify** live quotes, previous close, market cap, TTM P/E, TTM EPS, 1y target estimate, earnings date, and major US index levels (`S&P 500`, `Nasdaq`, `10-Yr Yield`, `VIX`).
  - Use browser spot-checks selectively for key tickers (not bulk scraping).
  - If Yahoo Finance shows a login wall, CAPTCHA, or bot check, stop immediately and rely on Google Search / primary sources instead (never attempt to bypass checks).
- Do **not** use Shibui Finance MCP or other third-party unofficial market-data MCP servers.
- Do **not** search or read Google Drive, Google Sheets, or Gmail unless the user explicitly requests it.
- Always cite the **source URL, timestamp/filing date, and reporting period** (e.g., fiscal vs. calendar year, GAAP vs. Non-GAAP) for key figures.
- Prefer official primary sources (`sec.gov`, company IR releases) for audited GAAP statements and Yahoo Finance for live market/quote snapshots; flag any data conflict or staleness instead of silently mixing numbers.

## Tooling Notes

- In `initiating-coverage` Task 5 (Report Assembly), ignore the Claude-specific instruction forbidding Python libraries for DOCX/XLSX; use Python (`openpyxl`, `python-docx`, `matplotlib`) or clean Markdown/HTML artifacts instead.
- All outputs are draft research work product for review and do not constitute investment advice.
