"""Configuration loading and validation.

Every screening parameter is adjustable through a YAML config file so that
scheduled jobs can be tuned without touching code. ``DEFAULT_CONFIG`` documents
the full set of knobs and their defaults.
"""

from __future__ import annotations

import copy
import os
from typing import Any, Optional

try:  # PyYAML is an optional-at-import-time dependency
    import yaml
except Exception:  # pragma: no cover
    yaml = None  # type: ignore


DEFAULT_CONFIG: dict[str, Any] = {
    # Which strategies to run. Any subset of {"graham", "buffett"}.
    "strategies": ["graham", "buffett"],
    # Universe of tickers to comb through. If empty, the SEC ticker list is
    # used (optionally capped by universe.limit).
    "universe": {
        # "list": screen `tickers` (or the first `limit` SEC tickers).
        # "nightly": the capped, diversified "hidden gems" engine below.
        "mode": "list",
        "tickers": [],
        "limit": 500,  # cap when pulling the full SEC ticker list
        "exchanges": [],  # reserved for future filtering
        # Index template for the nightly candidate pool: "" (curated seed),
        # "dow", "nasdaq100", or "sp500". When set, that index's constituents
        # are the universe, filtered by the nightly criteria below.
        "index": "",
        "extra_tickers": [],  # add your own names to the nightly candidate pool
        # Nightly "hidden gems" selection — capped, sector-diversified, rotating.
        "nightly": {
            "cap": 75,                       # stocks screened per night
            "market_cap_min": 100_000_000,   # $100M floor (skip tiny/illiquid)
            "market_cap_max": 20_000_000_000,  # $20B ceiling (skip mega-caps)
            "min_avg_volume": 100_000,       # shares/day liquidity floor
            "sectors": [],                   # empty = all industries
            "exclude_sectors": [],
            "countries": [],                 # empty = all (incl. international)
            "max_per_sector": 12,            # (legacy diversify helper; see below)
            "enrich_per_run": 40,            # Finnhub profiles to fetch per night
            "include_unknown": True,         # screen not-yet-enriched names too
            # Widen the candidate pool to the whole market: add the full SEC ticker
            # list (thousands of names). They start unclassified and get sector/
            # cap/volume filled in by the rotating enrichment over time.
            "include_sec_universe": True,
            # The nightly pick is a seeded stratified-random sample spanning
            # sectors × market-cap tiers × volume tiers. Tier edges (ascending):
            "mcap_tier_edges": [2_000_000_000, 10_000_000_000],   # small/mid/large
            "volume_tier_edges": [500_000, 2_000_000],            # low/mid/high
            "industries": [],                # empty = all (GICS sub-industry)
            # Skip a name the scheduled run already screened within this many days,
            # so the nightly report doesn't re-analyze the same stock too often
            # (0 disables). Manual analyses ignore this and never count toward it.
            "reanalyze_cooldown_days": 90,
        },
    },
    # Data-source knobs.
    "data": {
        # SEC requires a descriptive User-Agent with a contact email.
        "user_agent": "Stock-Comber (bobchang711@gmail.com)",
        "cache_dir": ".cache/stock_comber",
        "cache_ttl_hours": 24,
        "request_timeout": 30,
        "request_delay_seconds": 0.2,  # be polite to free endpoints
        "min_annual_years": 3,  # need at least this many years of data
        # Optional Tiingo API key (or set TIINGO_API_KEY). Tiingo is a *licensed*
        # price provider (real ToS + SLA); when a key is present it becomes the
        # primary price source ahead of the free Yahoo/Stooq chain. Secret:
        # env/DB write-only, never returned to the browser.
        "tiingo_api_key": None,
        # Optional Finnhub API key (or set FINNHUB_API_KEY). When present,
        # Finnhub enriches the universe (market cap / sector / country).
        "finnhub_api_key": None,
        # Optional Polygon.io API key (or set POLYGON_API_KEY). When present,
        # Polygon enriches the nightly universe (sector / market cap / volume) —
        # preferred over Finnhub for enrichment when both are set. Secret:
        # env/DB write-only, never returned to the browser.
        "polygon_api_key": None,
        # Seconds between Polygon calls (free tier is ~5/min → 12s).
        "polygon_min_interval": 12.0,
        # Spend a second Polygon call per name on the prior-day volume (for the
        # nightly volume-tier spread). Off halves the call budget but drops the
        # volume signal.
        "polygon_enrich_volume": True,
        # Seconds between Finnhub calls (free tier is ~60/min → ~1.1s).
        "finnhub_min_interval": 1.1,
        # Fetch Finnhub's metric bundle for every screened company (1 extra call
        # per ticker). Off by default to conserve the free-tier rate limit.
        "finnhub_enrich_results": False,
        # Run a per-strategy backtest as part of a full deep-dive analysis (one
        # extra price-history fetch). On by default; toggle off in Settings.
        "backtest_on_analysis": True,
        # Also compute a per-name "backtest edge" for every stock in the nightly
        # "hidden gems" report (one extra price-history fetch each). On by
        # default; toggle off in Settings to keep the nightly run lean.
        "backtest_in_nightly": True,
        # How many nightly backtest price-history fetches run concurrently.
        # Bounded (1–16) so we speed up the nightly run without hammering the
        # free price endpoint. 1 = fully serial (the old behaviour).
        "backtest_fetch_workers": 4,
    },
    # Persistence. Leave dsn null to read DATABASE_URL/POSTGRES_URL from the
    # environment (e.g. a free Neon Postgres). Without any DSN, runs are not
    # stored and the app works exactly as before.
    "storage": {
        "dsn": None,
        "persist_runs": True,   # store each completed screen run
        # The two settings below are read from this file / the YAML config only.
        # Values saved through /api/settings are ignored, because that endpoint
        # takes anonymous writes and these control deletion.
        #
        # Apply the retention policy after each CLI/worker run. Off by default:
        # pruning is a deliberate `storage-prune` until you opt in.
        "auto_prune": False,
        # What pruning keeps. The newest result per (ticker, strategy) always
        # survives, so the Full list never loses a company.
        "retention": {
            "runs_days": 30,      # full per-run result history
            "min_runs": 40,       # ...but never fewer than this many recent runs
            "audit_days": 14,     # API access log
            "searches_days": 90,  # ad-hoc search log
            "queue_days": 30,     # finished analysis-queue items
        },
    },
    # Graham "defensive investor" thresholds. All adjustable.
    "graham": {
        "min_revenue": 700_000_000,       # adequate size
        "min_current_ratio": 2.0,         # strong financial condition
        "max_debt_to_equity": 1.0,        # debt not overwhelming equity
        "long_term_debt_under_working_capital": True,
        "positive_earnings_years": 5,     # earnings stability
        "require_dividend": False,         # dividend record (optional)
        "min_earnings_growth_pct": 33.0,  # cumulative over the window
        "earnings_growth_years": 5,
        "max_pe": 15.0,                   # moderate price/earnings
        "max_pb": 1.5,                    # moderate price/book
        "max_pe_times_pb": 22.5,          # Graham number ceiling
        "require_positive_book_value": True,
        # A company must pass at least this fraction of criteria to "pass".
        "pass_ratio": 0.8,
    },
    # Buffett quality/moat thresholds. All adjustable.
    "buffett": {
        "min_roe_pct": 15.0,
        "roe_consistency_years": 5,       # ROE above target for N years
        "max_debt_to_equity": 0.5,
        "min_net_margin_pct": 10.0,
        "min_earnings_growth_pct": 50.0,  # cumulative over the window
        "earnings_growth_years": 5,
        "require_positive_fcf": True,
        "min_fcf_years": 3,
        "pass_ratio": 0.8,
    },
    # Piotroski F-Score: pass when the 9-signal score meets this floor.
    "piotroski": {
        "min_score": 7,
    },
    # Greenblatt "Magic Formula" (threshold-adapted): cheap + productive.
    "greenblatt": {
        "min_earnings_yield_pct": 8.0,
        "min_return_on_capital_pct": 20.0,
        "pass_ratio": 1.0,
    },
    # Peter Lynch GARP: fairly priced growth.
    "lynch": {
        "max_peg": 1.0,
        "min_growth_pct": 15.0,
        "max_growth_pct": 50.0,
        "max_debt_to_equity": 0.8,
        "pass_ratio": 0.75,
    },
    # Graham net-net (NCAV) deep value.
    "netnet": {
        "discount": 0.667,   # Graham's two-thirds-of-NCAV margin of safety
    },
    # User-defined custom criteria. Add rules of the form {metric} {op} {value};
    # include "custom" in `strategies` to run them. Metrics are the keys of the
    # computed metric bundle (see stock_comber/metrics.py METRIC_KEYS).
    "custom": {
        "pass_ratio": 1.0,   # by default every custom rule must pass
        "criteria": [
            # {"name": "Cheap", "metric": "pe_ratio", "op": "<=", "value": 12},
            # {"metric": "roe_pct", "op": ">=", "value": 20},
        ],
    },
    # Output/reporting knobs.
    "output": {
        "dir": "reports",
        # any of json/csv/markdown/html/rss. "rss" emits a nightly digest feed
        # (latest.xml) of the passing "hidden gems" — a static, no-PII feed.
        "formats": ["json", "csv", "markdown", "rss"],
        "only_passing": False,   # include near-misses in reports
        "top_n": 50,             # cap rows in human-readable reports
        "sort_by": "score_pct",
        # Absolute base URL used for links in the RSS digest. Point it at your
        # deployed dashboard; defaults to the project homepage.
        "site_url": "https://github.com/Bobs-Dev-Attic/Stock-Comber",
    },
    # Illustrative "value entry zone" shown in a deep-dive analysis (not advice —
    # a transparent margin-of-safety reference; see stock_comber/entry.py).
    "entry": {
        "enabled": True,
        "base_margin_of_safety": 0.25,   # base discount to the Graham fair value
        "min_margin_of_safety": 0.05,    # clamp floor after signal adjustments
        "max_margin_of_safety": 0.40,    # clamp cap after signal adjustments
    },
    # Scheduling knobs for local (APScheduler) runs. GitHub Actions uses its
    # own cron in .github/workflows/screen.yml.
    "schedule": {
        "enabled": False,
        "cron": "0 6 * * 1-5",   # 06:00 on weekdays
        "timezone": "UTC",
    },
    # Named custom jobs saved from the dashboard. Each job bundles a set of
    # tickers, the custom {metric, op, value} criteria, and which strategies to
    # run, so it can be re-loaded and re-run later. Persisted in the settings
    # blob (no dedicated table/endpoint). Each entry:
    #   {"name": "Cheap large-caps",
    #    "tickers": "AAPL, MSFT",
    #    "criteria": [{"metric": "pe_ratio", "op": "<=", "value": 15}],
    #    "strategies": ["graham", "buffett"]}
    "jobs": [],
    # Saved portfolios for the Portfolio Advisor. Each bundles a name, the
    # holdings ({ticker, shares}) and which strategies to score against:
    #   {"name": "Core", "holdings": [{"ticker": "AAPL", "shares": 10}],
    #    "strategies": ["graham", "buffett"]}
    "portfolios": [],
    # HTTP API behaviour: an access/audit log and a configurable per-client
    # rate limit. Both are enforced only when a database is configured (the
    # audit rows and the recent-request count both live in Postgres).
    "api": {
        "audit": True,                 # record every API request in api_audit
        "rate_limit": {
            "enabled": True,
            "max_requests": 120,       # allowed requests per window, per client
            "window_seconds": 60,      # sliding window length
            "scope": "ip",             # bucket by "ip" | "key" | "global"
        },
    },
}


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    """Recursively merge ``override`` into a copy of ``base``."""
    result = copy.deepcopy(base)
    for key, value in override.items():
        if (
            key in result
            and isinstance(result[key], dict)
            and isinstance(value, dict)
        ):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = copy.deepcopy(value)
    return result


def load_config(path: Optional[str] = None) -> dict[str, Any]:
    """Load config from ``path`` merged over :data:`DEFAULT_CONFIG`.

    Passing ``None`` returns the defaults. Missing files raise
    ``FileNotFoundError``; unreadable YAML raises the underlying parser error.
    """
    if path is None:
        return copy.deepcopy(DEFAULT_CONFIG)
    if not os.path.exists(path):
        raise FileNotFoundError(f"Config file not found: {path}")
    if yaml is None:  # pragma: no cover
        raise RuntimeError("PyYAML is required to load YAML config files")
    with open(path, "r", encoding="utf-8") as fh:
        user_cfg = yaml.safe_load(fh) or {}
    if not isinstance(user_cfg, dict):
        raise ValueError("Top-level config must be a mapping")
    return _deep_merge(DEFAULT_CONFIG, user_cfg)


def validate_config(cfg: dict[str, Any]) -> list[str]:
    """Return a list of human-readable problems (empty means valid)."""
    problems: list[str] = []
    valid_strategies = {"graham", "buffett", "custom", "piotroski",
                        "greenblatt", "lynch", "netnet"}
    strategies = cfg.get("strategies", [])
    if not strategies:
        problems.append("strategies must list at least one strategy")
    for s in strategies:
        if s not in valid_strategies:
            problems.append(f"unknown strategy: {s!r}")

    for strat in ("graham", "buffett", "custom", "greenblatt", "lynch"):
        pr = cfg.get(strat, {}).get("pass_ratio")
        if pr is not None and not (0.0 < pr <= 1.0):
            problems.append(f"{strat}.pass_ratio must be in (0, 1]")

    # Validate any custom criteria (lazy import avoids a cycle at module load).
    custom_criteria = cfg.get("custom", {}).get("criteria", [])
    if custom_criteria:
        from .criteria.custom import validate_criteria
        problems.extend(validate_criteria(custom_criteria))

    valid_formats = {"json", "csv", "markdown", "html", "rss"}
    for fmt in cfg.get("output", {}).get("formats", []):
        if fmt not in valid_formats:
            problems.append(f"unknown output format: {fmt!r}")

    limit = cfg.get("universe", {}).get("limit")
    if limit is not None and limit < 0:
        problems.append("universe.limit must be >= 0")

    cooldown = cfg.get("universe", {}).get("nightly", {}).get("reanalyze_cooldown_days")
    if cooldown is not None and (not isinstance(cooldown, (int, float)) or cooldown < 0):
        problems.append("universe.nightly.reanalyze_cooldown_days must be >= 0")

    index = cfg.get("universe", {}).get("index")
    if index:
        from .indices import index_keys
        if index not in index_keys():
            problems.append(
                f"unknown universe.index: {index!r} "
                f"(choose from {', '.join(index_keys())} or leave blank)")

    problems.extend(_validate_jobs(cfg.get("jobs", []), valid_strategies))
    problems.extend(_validate_portfolios(cfg.get("portfolios", []), valid_strategies))
    problems.extend(_validate_api(cfg.get("api", {})))
    problems.extend(_validate_storage(cfg.get("storage", {})))
    return problems


def _validate_storage(storage: Any) -> list[str]:
    """Validate the retention policy (positive whole numbers only — a zero or
    negative window would silently mean "delete everything")."""
    if not isinstance(storage, dict):
        return ["storage must be an object"]
    retention = storage.get("retention", {})
    if not isinstance(retention, dict):
        return ["storage.retention must be an object"]
    return [f"storage.retention.{k} must be a whole number >= 1"
            for k, v in retention.items()
            if isinstance(v, bool) or not isinstance(v, int) or v < 1]


def _validate_portfolios(portfolios: Any, valid_strategies: set) -> list[str]:
    """Validate the saved Portfolio Advisor list: each has a name, a list of
    holdings ({ticker, shares}) and optional strategies."""
    problems: list[str] = []
    if portfolios in (None, []):
        return problems
    if not isinstance(portfolios, list):
        return ["portfolios must be a list"]
    seen: set = set()
    for i, pf in enumerate(portfolios):
        where = f"portfolios[{i}]"
        if not isinstance(pf, dict):
            problems.append(f"{where} must be an object")
            continue
        name = pf.get("name")
        if not isinstance(name, str) or not name.strip():
            problems.append(f"{where}.name must be a non-empty string")
        else:
            key = name.strip().lower()
            if key in seen:
                problems.append(f"duplicate portfolio name: {name!r}")
            seen.add(key)
        holdings = pf.get("holdings", [])
        if not isinstance(holdings, list):
            problems.append(f"{where}.holdings must be a list")
        else:
            for j, h in enumerate(holdings):
                if not isinstance(h, dict) or not str(h.get("ticker", "")).strip():
                    problems.append(f"{where}.holdings[{j}] must have a ticker")
                    continue
                shares = h.get("shares")
                if shares not in (None, ""):
                    try:
                        if float(shares) < 0:
                            raise ValueError
                    except (TypeError, ValueError):
                        problems.append(f"{where}.holdings[{j}].shares must be a non-negative number")
        for s in pf.get("strategies", []) or []:
            if s not in valid_strategies:
                problems.append(f"{where}: unknown strategy {s!r}")
    return problems


def _validate_api(api: Any) -> list[str]:
    """Validate the ``api`` block (audit flag + rate-limit settings)."""
    problems: list[str] = []
    if api in (None, {}):
        return problems
    if not isinstance(api, dict):
        return ["api must be an object"]
    rl = api.get("rate_limit", {})
    if rl:
        if not isinstance(rl, dict):
            return ["api.rate_limit must be an object"]
        mx = rl.get("max_requests")
        if mx is not None and (not isinstance(mx, (int, float)) or mx < 1):
            problems.append("api.rate_limit.max_requests must be >= 1")
        win = rl.get("window_seconds")
        if win is not None and (not isinstance(win, (int, float)) or win < 1):
            problems.append("api.rate_limit.window_seconds must be >= 1")
        scope = rl.get("scope")
        if scope is not None and scope not in ("ip", "key", "global"):
            problems.append("api.rate_limit.scope must be one of ip, key, global")
    return problems


def _validate_jobs(jobs: Any, valid_strategies: set) -> list[str]:
    """Validate the saved-jobs list (see ``DEFAULT_CONFIG['jobs']``)."""
    problems: list[str] = []
    if jobs in (None, []):
        return problems
    if not isinstance(jobs, list):
        return ["jobs must be a list"]
    seen: set = set()
    for i, job in enumerate(jobs):
        where = f"jobs[{i}]"
        if not isinstance(job, dict):
            problems.append(f"{where} must be an object")
            continue
        name = job.get("name")
        if not isinstance(name, str) or not name.strip():
            problems.append(f"{where}.name must be a non-empty string")
        else:
            key = name.strip().lower()
            if key in seen:
                problems.append(f"duplicate job name: {name!r}")
            seen.add(key)
        if "tickers" in job and not isinstance(job["tickers"], str):
            problems.append(f"{where}.tickers must be a string")
        if job.get("pick") not in (None, ""):
            try:
                if int(job["pick"]) < 0:
                    raise ValueError
            except (TypeError, ValueError):
                problems.append(f"{where}.pick must be a non-negative integer")
        for s in job.get("strategies", []) or []:
            if s not in valid_strategies:
                problems.append(f"{where}: unknown strategy {s!r}")
        criteria = job.get("criteria", []) or []
        if criteria:
            from .criteria.custom import validate_criteria
            problems.extend(f"{where}: {p}" for p in validate_criteria(criteria))
    return problems
