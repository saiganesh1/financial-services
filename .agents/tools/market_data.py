#!/usr/bin/env python3
"""Zero-dependency US equity research data helper.

Supports three data sources:
  1. Alpha Vantage REST API (reads ALPHA_VANTAGE_API_KEY from environment)
  2. SEC EDGAR official API (free, no key required)
  3. Shibui Finance remote MCP over Streamable HTTP (free, no key required)

Usage examples:
  python3 .agents/tools/market_data.py av quote AAPL
  python3 .agents/tools/market_data.py av earnings AAPL
  python3 .agents/tools/market_data.py av income AAPL
  python3 .agents/tools/market_data.py av balance AAPL
  python3 .agents/tools/market_data.py av cashflow AAPL
  python3 .agents/tools/market_data.py av daily AAPL
  python3 .agents/tools/market_data.py av news AAPL

  python3 .agents/tools/market_data.py sec filings AAPL [--limit 10]
  python3 .agents/tools/market_data.py sec facts AAPL

  python3 .agents/tools/market_data.py shibui tools
  python3 .agents/tools/market_data.py shibui call get_database_schema '{}'
  python3 .agents/tools/market_data.py shibui call stock_data_query '{"query": "..."}'
"""

from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

SEC_USER_AGENT = os.environ.get(
    "SEC_USER_AGENT", "AntigravityEquityResearch contact@example.com"
)
SHIBUI_MCP_URL = "https://mcp.shibui.finance/mcp"
AV_BASE_URL = "https://www.alphavantage.co/query"

AV_FUNCTION_MAP = {
    "quote": "GLOBAL_QUOTE",
    "earnings": "EARNINGS",
    "income": "INCOME_STATEMENT",
    "balance": "BALANCE_SHEET",
    "cashflow": "CASH_FLOW",
    "daily": "TIME_SERIES_DAILY",
    "overview": "OVERVIEW",
    "news": "NEWS_SENTIMENT",
    "insider": "INSIDER_TRANSACTIONS",
}

_last_av_call = 0.0


def _http_get_json(url: str, headers: dict[str, str] | None = None) -> Any:
    req = urllib.request.Request(url, headers=headers or {})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _av_call(action: str, symbol: str) -> Any:
    global _last_av_call
    api_key = os.environ.get("ALPHA_VANTAGE_API_KEY")
    if not api_key:
        raise RuntimeError(
            "ALPHA_VANTAGE_API_KEY is not set in the environment. "
            "Configure it as a secure secret before calling Alpha Vantage."
        )
    fn = AV_FUNCTION_MAP.get(action.lower(), action.upper())
    wait = 1.2 - (time.monotonic() - _last_av_call)
    if wait > 0:
        time.sleep(wait)

    params: dict[str, str] = {"function": fn, "apikey": api_key}
    if fn == "NEWS_SENTIMENT":
        params["tickers"] = symbol.upper()
    else:
        params["symbol"] = symbol.upper()

    url = f"{AV_BASE_URL}?{urllib.parse.urlencode(params)}"
    data = _http_get_json(url)
    _last_av_call = time.monotonic()

    if isinstance(data, dict) and (
        data.get("Information") or data.get("Note") or data.get("Error Message")
    ):
        msg = data.get("Information") or data.get("Note") or data.get("Error Message")
        raise RuntimeError(f"Alpha Vantage ({fn}) returned notice: {msg}")
    return data


def _sec_cik_for_ticker(ticker: str) -> tuple[str, str]:
    tickers = _http_get_json(
        "https://www.sec.gov/files/company_tickers.json",
        headers={"User-Agent": SEC_USER_AGENT},
    )
    target = ticker.upper()
    for entry in tickers.values():
        if entry.get("ticker", "").upper() == target:
            return str(entry["cik_str"]).zfill(10), entry.get("title", target)
    raise ValueError(f"Ticker {target!r} not found in SEC EDGAR ticker list.")


def _sec_filings(ticker: str, limit: int = 10) -> dict[str, Any]:
    cik, title = _sec_cik_for_ticker(ticker)
    sub = _http_get_json(
        f"https://data.sec.gov/submissions/CIK{cik}.json",
        headers={"User-Agent": SEC_USER_AGENT},
    )
    recent = sub.get("filings", {}).get("recent", {})
    forms = recent.get("form", [])
    dates = recent.get("filingDate", [])
    report_dates = recent.get("reportDate", [])
    accessions = recent.get("accessionNumber", [])
    docs = recent.get("primaryDocument", [])

    cik_int = str(int(cik))
    results = []
    for i, form in enumerate(forms):
        if form not in ("10-K", "10-Q", "8-K", "DEF 14A", "10-K/A", "10-Q/A"):
            continue
        acc = accessions[i]
        acc_nodash = acc.replace("-", "")
        doc = docs[i]
        results.append(
            {
                "form": form,
                "filingDate": dates[i],
                "reportDate": report_dates[i] if i < len(report_dates) else "",
                "accessionNumber": acc,
                "url": f"https://www.sec.gov/Archives/edgar/data/{cik_int}/{acc_nodash}/{doc}",
            }
        )
        if len(results) >= limit:
            break

    return {
        "ticker": ticker.upper(),
        "name": sub.get("name", title),
        "cik": cik,
        "sicDescription": sub.get("sicDescription", ""),
        "filings": results,
    }


def _sec_facts(ticker: str) -> dict[str, Any]:
    cik, title = _sec_cik_for_ticker(ticker)
    facts = _http_get_json(
        f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json",
        headers={"User-Agent": SEC_USER_AGENT},
    )
    gaap = facts.get("facts", {}).get("us-gaap", {})
    concepts = [
        "Revenues",
        "RevenueFromContractWithCustomerExcludingAssessedTax",
        "GrossProfit",
        "OperatingIncomeLoss",
        "NetIncomeLoss",
        "EarningsPerShareDiluted",
        "Assets",
        "Liabilities",
        "StockholdersEquity",
        "CashAndCashEquivalentsAtCarryingValue",
        "NetCashProvidedByUsedInOperatingActivities",
    ]
    summary: dict[str, list[dict[str, Any]]] = {}
    for concept in concepts:
        if concept not in gaap:
            continue
        units = gaap[concept].get("units", {})
        unit_key = "USD" if "USD" in units else next(iter(units.keys()), None)
        if not unit_key:
            continue
        rows = [
            {
                "end": r.get("end"),
                "val": r.get("val"),
                "form": r.get("form"),
                "fp": r.get("fp"),
                "fy": r.get("fy"),
                "filed": r.get("filed"),
                "unit": unit_key,
            }
            for r in units[unit_key]
            if r.get("form") in ("10-K", "10-Q")
        ]
        rows.sort(key=lambda x: (x.get("end") or "", x.get("filed") or ""), reverse=True)
        # Keep most recent 8 distinct (end, form) observations
        seen: set[tuple[Any, Any]] = set()
        deduped = []
        for r in rows:
            k = (r["end"], r["form"])
            if k in seen:
                continue
            seen.add(k)
            deduped.append(r)
            if len(deduped) >= 8:
                break
        if deduped:
            summary[concept] = deduped
    return {"ticker": ticker.upper(), "name": title, "cik": cik, "us_gaap": summary}


def _shibui_rpc(method: str, params: dict[str, Any]) -> Any:
    payload = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
    req = urllib.request.Request(
        SHIBUI_MCP_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = resp.read().decode("utf-8")
    for line in raw.splitlines():
        if line.startswith("data: "):
            return json.loads(line[6:])
    return json.loads(raw)


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__.strip())
        return 1

    provider = argv[0].lower()
    cmd = argv[1].lower()

    if provider == "av":
        if len(argv) < 3:
            print("Usage: market_data.py av <quote|earnings|income|balance|cashflow|daily|news|insider|overview> <TICKER>", file=sys.stderr)
            return 1
        out = _av_call(cmd, argv[2])
    elif provider == "sec":
        if len(argv) < 3:
            print("Usage: market_data.py sec <filings|facts> <TICKER> [--limit N]", file=sys.stderr)
            return 1
        ticker = argv[2]
        if cmd == "filings":
            limit = 10
            if "--limit" in argv:
                limit = int(argv[argv.index("--limit") + 1])
            out = _sec_filings(ticker, limit=limit)
        elif cmd == "facts":
            out = _sec_facts(ticker)
        else:
            raise ValueError(f"Unknown sec command: {cmd}")
    elif provider == "shibui":
        if cmd == "tools":
            res = _shibui_rpc("tools/list", {})
            out = [
                {"name": t["name"], "description": t.get("description", "")}
                for t in res.get("result", {}).get("tools", [])
            ]
        elif cmd == "call":
            if len(argv) < 3:
                print("Usage: market_data.py shibui call <tool_name> ['<json_args>']", file=sys.stderr)
                return 1
            tool_name = argv[2]
            args = json.loads(argv[3]) if len(argv) >= 4 else {}
            out = _shibui_rpc("tools/call", {"name": tool_name, "arguments": args})
        else:
            raise ValueError(f"Unknown shibui command: {cmd}")
    else:
        raise ValueError(f"Unknown provider: {provider!r} (expected av, sec, or shibui)")

    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main(sys.argv[1:]))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")[:500]
        print(f"HTTP {exc.code}: {body}", file=sys.stderr)
        raise SystemExit(1)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1)
