# US Equity Research Workspace Guidelines

## Data Sourcing Priority (Use Before Web Search)

Use the zero-dependency helper script `.agents/tools/market_data.py` to fetch real market and filing data:

1. **SEC EDGAR (Official, Free, No Key / No Quota)** — primary source for filings & audited GAAP numbers:
   - Recent `10-K`, `10-Q`, `8-K`, `DEF 14A` links: `python3 .agents/tools/market_data.py sec filings <TICKER> --limit 10`
   - Recent XBRL financial facts: `python3 .agents/tools/market_data.py sec facts <TICKER>`
2. **Shibui Finance Remote MCP (Free, No Key)** — screening, historical prices, fundamentals, technicals, peer comparisons:
   - List tools: `python3 .agents/tools/market_data.py shibui tools`
   - Call any tool: `python3 .agents/tools/market_data.py shibui call <tool_name> '<json_args>'`
   - Always call `get_database_schema`, then `get_query_patterns`, before writing `stock_data_query` calls (prevents timeouts/wrong results).
3. **Alpha Vantage REST API (Reads `$ALPHA_VANTAGE_API_KEY` from Environment)** — quotes, earnings history, income statement:
   - `python3 .agents/tools/market_data.py av quote <TICKER>`
   - `python3 .agents/tools/market_data.py av earnings <TICKER>`
   - `python3 .agents/tools/market_data.py av income <TICKER>`
   - **Free-tier limits:** `25 requests/day` and `1 request/second`. Never waste calls on `overview` (premium-only on free keys); use SEC EDGAR and Shibui Finance first to conserve Alpha Vantage quota.
   - Never print, log, or commit `$ALPHA_VANTAGE_API_KEY`.
4. **Web Search** — supplement with latest press releases, earnings-call highlights, and publicly reported consensus estimates (always cite source and date).

## Privacy & Tooling Rules

- Do **not** search or read Google Drive, Google Sheets, or Gmail unless the user explicitly requests it.
- In `initiating-coverage` Task 5 (Report Assembly), ignore the Claude-specific line forbidding Python libraries for DOCX/XLSX; use Python (`openpyxl`, `python-docx`, `matplotlib`) or clean Markdown/HTML artifacts instead.
- All outputs are draft research work product for review and do not constitute investment advice.
