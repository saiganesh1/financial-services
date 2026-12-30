# US Equity Research Workspace Guidelines

## Data Sourcing Policy

- Use **Google Search** (and browsing public primary sources found via search, such as `sec.gov` filings, official investor relations pages, and earnings releases) as the **only** external data tool.
- Do **not** use Shibui Finance MCP or other third-party unofficial market-data MCP servers.
- Do **not** search or read Google Drive, Google Sheets, or Gmail unless the user explicitly requests it.
- Always cite the **source URL, publication/filing date, and reporting period** (e.g., fiscal vs. calendar year, GAAP vs. Non-GAAP) for key figures.
- Prefer official primary sources (`sec.gov`, company IR releases) over third-party blogs or aggregators; flag any data conflict or staleness instead of silently mixing numbers.

## Tooling Notes

- In `initiating-coverage` Task 5 (Report Assembly), ignore the Claude-specific instruction forbidding Python libraries for DOCX/XLSX; use Python (`openpyxl`, `python-docx`, `matplotlib`) or clean Markdown/HTML artifacts instead.
- All outputs are draft research work product for review and do not constitute investment advice.
