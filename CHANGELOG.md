# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.101.0] - 2026-12-31

### Changed
- **Scheduled runs are turned off.** `screen.yml` and `analyze.yml` have no `schedule:` trigger and
  run on demand only; `schedule.HOSTED_SCHEDULING` is the master switch. The dashboard says so
  instead of counting down, no longer queues every search for a worker that isn't coming, and no
  longer polls forever on a pending queue item.
- **One raw snapshot per ticker** in `raw_fundamentals` instead of one per ticker per run (plus the
  last snapshot carrying news sentiment). The Analytics sentiment chart now counts each company once.
- **Reports are a 14-day workflow artifact**, not git history. Only `public/data/latest.json` (now
  compact) and `public/feed.xml` are committed.
- The database schema script runs once per process instead of on every storage call.
- A price source that answers 429 is skipped for the rest of the run.

### Added
- **Retention policy** (`storage.retention`) with `stock-comber storage-report` and `storage-prune`
  (dry run unless `--yes`; `--compact` returns the space; `--reset-raw` rescues a completely full
  database), also available from the Maintenance workflow. `storage.auto_prune` (default off)
  applies it after each run. The newest result per (ticker, strategy) is always kept.
- CI job running the retention SQL against a real Postgres.

### Fixed
- A full database no longer risks failing every endpoint on the schema check.

## [0.100.0] - 2026-08-24

### Changed
- **Older Analysis-history rows now open a fresh analysis instead of the editor.** v0.99.0 reopened
  the stored read-out for rows saved with it, but rows recorded before that (summary-only, no stored
  analysis) fell back to the holdings editor. They now run a fresh analysis of that portfolio and
  show it, so clicking any history row always opens an analysis.

## [0.99.0] - 2026-08-24

### Changed
- **Clicking an Analysis-history row now reopens that analysis.** Portfolio analyses are stored in
  full, so a history row (on the Portfolio tab and the History tab's Portfolio-analyses card)
  reopens the exact read-out for that run rather than the holdings editor. Rows saved before this
  change (summary-only) fall back to opening the editor.

## [0.98.0] - 2026-08-24

### Changed
- **Portfolio: clicking an Analysis-history row opens the Edit dialog with the holdings.** Each row
  in the Portfolio tab's Analysis history is now clickable and opens the holdings editor for that
  portfolio (previously the rows were inert).

## [0.97.0] - 2026-08-24

### Added
- **Export a portfolio analysis as CSV (and JSON).** The Portfolio Advisor read-out gains **⭳ CSV**
  and **⭳ JSON** buttons — the CSV carries a summary block (portfolio, strategies, score, total
  value, passing) followed by the holdings table (ticker, shares, price, value, weight, score,
  valuation, buy-below, sell-above, action) and the suggested target weights; the JSON is the full
  analysis object. Files are named `stock-comber-portfolio-<name>-<date>`.

## [0.96.0] - 2026-08-24

### Fixed
- **History tab no longer errors with "(job.tickers || []).filter is not a function".** A saved
  custom job whose `tickers` (or `strategies`) were stored as a string rather than an array crashed
  the whole History load once the scheduled runs were folded into Activity (v0.91.0). `jobScreens`
  now accepts array- or string-valued tickers, the strategy pills coerce non-arrays, and the
  upcoming-rows build is wrapped so one malformed job can never break the History tab again.

## [0.95.0] - 2026-08-24

### Added
- **Portfolio analyses now show on the History tab.** A new **Portfolio analyses** card lists the
  portfolio analyses you've run (when, portfolio, score, value, passing) across all portfolios,
  from the same browser-kept store as the Portfolio tab. Click a row to open that portfolio on the
  Portfolio tab.

### Fixed
- **The Activity list no longer looks blank when the nightly schedule is off.** With the scheduled
  run disabled and no stored runs, Activity now shows an "⏰ Scheduled nightly run is off — enable it
  under Jobs → Scheduled report" hint instead of an empty table. The Activity heading counts only
  real scheduled runs, not that hint.

## [0.94.0] - 2026-08-24

### Added
- **Saved fund analyses now show on the History tab too.** A new **Saved fund analyses** card on
  History lists the Fund X-rays you've run (when, fund, score, grade, coverage) — the same
  browser-kept store as the Funds tab. Click a row to reopen the full analysis on the Funds tab.

## [0.93.0] - 2026-08-24

### Added
- **Export a fund analysis as JSON too.** Alongside the ⭳ CSV button, the Fund X-ray read-out now
  offers **⭳ JSON** — the complete analysis object (scores, coverage, concentration, sectors,
  holdings, suggestions) as `stock-comber-fund-<symbol>-<date>.json`.

## [0.92.0] - 2026-08-24

### Added
- **Export a fund analysis as CSV.** The Fund X-ray read-out gains a **⭳ CSV** button that
  downloads the analysis — a fund-level summary block (score, grade, quality, diversification,
  coverage, concentration, top sector) followed by the full holdings table (ticker, weight,
  sector, score, pass/fail, valuation, covered). Works on a fresh analysis or a reopened saved one.

## [0.91.0] - 2026-08-24

### Changed
- **History: the "Upcoming scheduled jobs" card is gone; its runs now sit atop Activity.** The
  next scheduled runs (the nightly "hidden gems" screen + each saved custom job) appear as
  ⏰ scheduled rows pinned at the top of the single Activity timeline, above the pending deep-dive
  queue and the completed runs/jobs/searches — one list instead of two. The Activity heading now
  counts both scheduled and active items, and the schedule-edit link moved into the Activity note.

## [0.90.0] - 2026-08-24

### Fixed
- **The Funds "Saved analyses" section is now always visible.** It previously stayed hidden until
  the first analysis was saved, so the feature looked absent. It now shows on the Funds tab with an
  empty-state hint ("No saved analyses yet…") and reveals the **Clear** button only once there are
  entries.

## [0.89.0] - 2026-08-24

### Added
- **Saved fund analyses.** Every Fund X-ray is now saved and retrievable — a **Saved analyses**
  card on the Funds tab lists past runs (when, fund, score, grade, coverage); click one to reopen
  the exact read-out, delete individual entries, or clear all. Kept in this browser
  (`localStorage` `sc_fundhistory`, capped at 30) — the fund equivalent of the portfolio history.

## [0.88.0] - 2026-08-24

### Added
- **Fund X-ray tab.** A new **🧩 Funds** tab deconstructs an ETF or mutual fund into its top
  holdings and scores it **fund-weighted** against the selected strategies, with a diversity &
  balance read-out (sector spread, top-10 weight, effective holdings/sectors) and an overall
  0–100 score + letter grade. Overall = 65% fund-weighted strategy quality + 35%
  diversification.
- **Bundled fund snapshots + custom paste.** Ten popular funds ship as curated top-holdings
  snapshots (SPY, VOO, IVV, VTI, QQQ, SCHD, DIA, VUG, VTV, VYM); any other fund can be analyzed
  by pasting `TICKER, weight%` holdings.
- **Reads the stored universe (no rate limits) + queue the gaps.** Fund analysis scores against
  already-screened results only — no upstream calls — so it never hits an API rate limit.
  Holdings not yet screened show as **pending** with a one-click **Queue** that enqueues them for
  the background worker; re-analyze later for fuller coverage. New `stock_comber/funds.py`
  (pure, tested) served via `/api/screen?funds=1` and `?fund=SYM` / `?fund_holdings=[…]`.

## [0.87.0] - 2026-08-24

### Changed
- **Buy-below / sell-above now show the % from the current price.** Each target in the
  Portfolio analysis table displays its signed distance from today's price (e.g.
  `$190.00 / −5.0%`, `$220.00 / +10.0%`), so the gap to act on reads at a glance.

## [0.86.0] - 2026-08-24

### Added
- **Ticker autocomplete in the Portfolio Edit dialog.** Each holding's ticker field now
  suggests matching symbols (name + ticker) as you type, backed by `/api/tickers` — the same
  source as Manual search. Arrow keys / Enter or a click picks a suggestion; Escape dismisses
  the list without closing the dialog.

## [0.85.0] - 2026-08-24

### Changed
- **Portfolio holdings now live in an Edit dialog.** The Portfolio page shows a compact
  summary card (name, holding count, strategies) with an **✎ Edit** button that opens a
  dialog for adding holdings and picking strategies — the same modal pattern as Jobs.
- **Save As… and Delete.** The dialog adds **Save As…** (write the current holdings under a
  new name, keeping the original) alongside **Save** (overwrite in place) and **Delete**
  (remove the selected portfolio). Renaming carries that portfolio's analysis history along.

### Added
- **Per-portfolio analysis history.** Each analysis is recorded (when, score, total value,
  passing count) under an **Analysis history** card, kept per portfolio in this browser
  (`localStorage` `sc_pfhistory`, capped at 50 entries) with a **Clear** button.

## [0.84.0] - 2026-08-24

### Added
- **Saved column layouts.** A new **▦ Layouts** menu (next to Columns) saves the current set
  and order of visible columns under a name and re-applies it in one click — the column
  equivalent of the filter presets. Stored in `localStorage` (`sc_colpresets`).

### Changed
- **The top pager now sits on the Columns / Export toolbar row.** The ← Prev / Next → control
  is inline with the Columns, Layouts and Export menus instead of on its own line above the
  table.

## [0.83.0] - 2026-08-24

### Changed
- **The Full-list pager now also shows above the table.** With more than 250 rows the
  ← Prev / Next → pager appears both above and below the list, so pagination is visible
  without scrolling to the bottom.
- **Export is clearer about exporting the current filtered view.** The **Export** menu's
  CSV/JSON items are relabelled "Download CSV/JSON (current view)" and note that they export
  every row matching the current filters & sort — not just the visible page. (This was
  already the behaviour; the labels just make it explicit.)

## [0.82.0] - 2026-08-24

### Added
- **Total record count under the Full list.** A line beneath the table shows the number of
  records — e.g. `600 records`, or `10 of 600 records` when a filter is narrowing the list —
  regardless of pagination.

## [0.81.0] - 2026-08-24

### Added
- **The Full list is paginated at 250 rows per page.** When more than 250 rows match, a
  pager (← Prev / Next → with a "Page X of Y · rows a–b of N" readout) appears below the
  table. Sorting, grouping, or changing any filter resets to the first page; grouping paginates
  the sorted rows first, then groups the current page. Fewer than 250 rows show no pager.

## [0.80.0] - 2026-08-24

### Changed
- **Portfolio Advisor buy/sell targets now sit close to the current price.** The
  *Buy below* / *Sell above* levels were anchored to Graham fair value and could land
  far from where a stock actually trades. They're now anchored to the **current price**
  as tight actionable bands — roughly a 5% dip to add on and a 10% run-up to trim into —
  tilted by the valuation verdict (tighter on the buy side when a name looks cheap,
  tighter on the sell side when it looks rich), and always within ~15% of the price. The
  valuation verdict still compares price to Graham fair value.

## [0.79.0] - 2026-08-23

### Added
- **Portfolio Advisor.** A new **💼 Portfolio** tab lets you build one or more portfolios
  of holdings (ticker + shares) and score them against the strategies you pick. The analysis
  shows a value-weighted **portfolio score**, total value and how many holdings pass, and a
  per-holding table with **weight**, score, a valuation verdict, and **buy-below / sell-above
  target prices** derived from Graham fair value (buy ≥25% below, trim ≥10% above). It also
  surfaces **balance suggestions** (single-position and sector concentration, over/undervalued
  names, weak scorers, diversification) and **suggested target weights** tilted toward
  higher-scoring holdings. Portfolios are saved in settings (`portfolios`), and the analysis
  runs through the existing `/api/screen` endpoint via a new `portfolio=` parameter (no new
  serverless function). New pure module `stock_comber/portfolio.py`; educational only — not
  investment advice.

## [0.78.0] - 2026-08-23

### Added
- **Saved filter presets on the Full list.** A new **★ Presets** menu lets you save the
  current set of column filters under a name and re-apply it later (or delete it). Presets
  are stored in `localStorage` (`sc_filterpresets`).

### Changed
- **The active column-filter icon stands out more.** A column with a filter now shows its
  funnel icon in bold with an accent-tinted background and outline, so filtered columns are
  easy to spot at a glance.

## [0.77.0] - 2026-08-23

### Changed
- **History tables now use the same filter icon + fly-out menu as the Full list.** The
  inline filter row on the Upcoming scheduled jobs, Activity, and Searches tables is
  replaced by a filter icon in each header; clicking it opens the shared operator menu
  (Contains, Does not contain, Greater than, Less than, Between, Equals, Not equal), each
  flying out to a value input. The filter-menu implementation is refactored into a shared
  `showFilterMenu()` used by both the Full list and History; the now-unused inline
  filter-row CSS was removed.

## [0.76.0] - 2026-08-23

### Changed
- **Full-list column filters are now a per-column funnel icon + fly-out menu.** The
  always-visible filter row is replaced by a small filter icon in each column header.
  Clicking it opens a menu of filtering options; each operator (Greater than, Less than,
  Between, Equals, Not equal, Contains, … for numbers; Contains / Does not contain for
  text) flies out to an input where you enter the value(s) and Apply. The active icon is
  highlighted, and each menu offers a Clear filter item. The underlying filter expression
  and matching are unchanged (so k/m/b/t and % suffixes still work), and the global Clear
  filters button still resets everything. (The History tables keep their inline filter
  row.)

## [0.75.0] - 2026-08-23

### Added
- **Per-column filter rows on the History tables.** The **Upcoming scheduled jobs**,
  **Activity**, and **Searches** tables each get a filter row under their headers, using
  the same value/formula syntax as the Full list (text substring; numeric `>`, `<`,
  `>=`, `<=`, `=`, `!=`; ranges `10..20`; `!` to exclude) matched against each cell's
  rendered text. A `MutationObserver` re-applies active filters when a table refreshes
  its rows in place.

## [0.74.0] - 2026-08-23

### Added
- **Per-column filters on the Full list.** A filter row under the column headers lets
  you filter each column by value or formula. Text columns (Ticker, Strategy, Sector,
  Pass, Last analyzed) match by substring; numeric columns accept comparison operators
  (`>`, `<`, `>=`, `<=`, `=`, `!=`), ranges (`10..20` or `10-20`), the magnitude
  suffixes `k`/`m`/`b`/`t` and `%`, and a bare value falls back to a substring match on
  the shown cell. Prefix any filter with `!` to exclude. Filters combine (all must
  match) with the existing index / ticker-name / "Passing only" filters, persist in
  `localStorage`, and a **Clear filters** button appears while any are active.

## [0.73.0] - 2026-08-23

### Removed
- **The Criteria field is gone from the Custom job dialog.** Since custom jobs no
  longer emit a `custom` strategy row (v0.72.0), the `metric op value` criteria
  builder was inert, so it's been removed from the dashboard: a custom job is now
  just a name, a ticker pool (with the optional random "pick"), and the chosen
  strategies. The criteria builder (`addCritRow`/`readCriteria`/`updateCustomCount`),
  its markup and styles are removed; save/run/edit no longer read or send criteria.
  The `/api/screen` `custom=` parameter is unchanged (still available to the API).

## [0.72.0] - 2026-08-23

### Changed
- **Custom jobs no longer write a `custom` strategy row.** A saved custom job now
  screens its ticker pool with the selected built-in strategies (or the Graham +
  Buffett defaults) only — it no longer emits the `custom` pseudo-strategy, so the
  Full list stays free of ad-hoc `custom` rows. Any criteria saved on a job are kept
  but no longer scored into a persisted result. This supersedes v0.69.0: the deep
  analysis (`analysis._full_config`, `process_queue`, `/api/analyze`) reverts to the
  six built-in lenses only and no longer re-adds `custom` for job-pool tickers
  (`_jobs_criteria_for` removed). `_job_config` drops `custom` even if explicitly
  selected.

## [0.71.0] - 2026-08-23

### Added
- **Purge all stored results for a strategy.** New `purge-strategy --strategy <name> --yes`
  CLI command (and a manual **Maintenance** workflow with a `purge_strategy` dispatch
  input) permanently deletes every stored result under that strategy — e.g. `custom` —
  and drops any run left with no results. Destructive and gated behind `--yes`. New
  `Storage.delete_results_by_strategy(strategy)`. Used to clear the ad-hoc `custom`
  rows off the Full list.

## [0.70.0] - 2026-08-23

### Added
- **Re-run every ticker currently on a given strategy.** `analyze-queue` gains a
  `--reseed-strategy <name>` option (and the **Analysis queue worker** workflow a
  matching `reseed_strategy` dispatch input) that enqueues every ticker with a stored
  result under that strategy — e.g. `custom` — for a fresh full analysis. Combined
  with v0.69.0, a re-analysed custom-job ticker now regains its real strategy rows
  (the six built-in lenses) plus a refreshed `custom` row. New
  `Storage.tickers_with_strategy(strategy, limit)`.

## [0.69.0] - 2026-08-23

### Fixed
- **A deep analysis no longer drops a custom job's strategy from the Full list.**
  The deep "Analyze" pass ran only the six built-in lenses, so a ticker that a
  custom job had screened with its own criteria lost that **Custom criteria** row
  once it was analyzed. Now, if the ticker belongs to a saved custom job's ticker
  pool, that job's criteria are re-evaluated as part of the analysis (the union of
  criteria across every job whose pool contains it, de-duplicated), so the strategy
  the job used stays reflected. New helpers `analysis._jobs_criteria_for()` and an
  optional `criteria` argument to `analysis._full_config()`; applied on both the
  queue worker (`process_queue`) and the on-demand `/api/analyze` endpoint.

## [0.68.0] - 2026-08-23

### Changed
- **Saving a Custom Job no longer prompts for an API key.** The settings-write
  endpoint already accepts saves without a key, so the dashboard now saves jobs
  directly — no more "Enter your API key to save jobs" pop-up. A key remembered on
  the Settings page is still attached silently when present; if none is stored, the
  save proceeds keyless (rate-limited and DB-gated as before).

## [0.67.0] - 2026-08-23

### Changed
- **Custom jobs: criteria are now optional and Tickers is a random-draw pool.** A
  saved job's **Ticker pool** is the set of names it may screen, and a new
  **Randomly pick** count (optional) draws that many at random from the pool on each
  run — the job's selected strategies (plus optional `metric op value` criteria) are
  applied to the drawn set. Blank/0 keeps the whole pool. The Custom-job dialog no
  longer requires a criterion (it starts empty); saving needs a name plus a pool (or
  at least one criterion). Scheduled runs draw a different subset each time, seeded by
  the rotation tick + job name so a workflow retry screens the same set; "Run now"
  draws a fresh random subset client-side. New job field `pick` (validated as a
  non-negative integer).

## [0.66.0] - 2026-08-23

### Changed
- **Scheduled-report dialog layout polish.** The **Enabled** checkbox is now a
  pill **toggle switch**, and **Frequency / Every / Time (Minute past the hour) /
  Days** are arranged in a **responsive 2-column grid** that collapses to a single
  column on narrow/mobile screens (≤520px). The "Every" cell still shows only in
  interval mode.

## [0.65.0] - 2026-08-23

### Changed
- **Nightly "hidden gems" universe settings moved into the Scheduled-report
  Configure dialog.** The candidate-pool / gem-profile fields (mode, index
  template, nightly count, market-cap & volume bands, cooldown, per-sector cap,
  enrichment budget, sector/industry/country filters, extra tickers) now live in
  **Jobs → Scheduled report → Configure**, next to the schedule itself, and are
  saved with it. They're removed from the Settings page. (The strategy thresholds
  still open from the Strategies list on Settings.)
- **Removed the "Next runs" list from the Scheduled-report dialog** — the same
  upcoming runs are shown on the History tab's *Upcoming scheduled jobs* card, so
  the in-dialog list was redundant.
- The Scheduled-report **Save** no longer requires an API key (consistent with
  v0.64.0's open settings save); it sends one only if this browser has it stored.

## [0.64.0] - 2026-08-23

### Changed
- **Saving settings no longer requires `STOCK_COMBER_API_KEY`.** The settings write
  endpoint (`POST /api/settings`) previously rejected any save without the matching
  key; it now accepts saves without one, so the dashboard's **Save settings** works
  out of the box. Writes are still gated by the per-client **rate limiter** and by
  requiring a configured **database** (`DATABASE_URL`). If `STOCK_COMBER_API_KEY` is
  set *and* a key is supplied it must still match (a typo is caught), but a
  missing/blank key is accepted. The key still gates the other write/export
  endpoints (`/api/export`, `/api/queue`). The client no longer blocks the save when
  the Export / API key field is blank, and the key field is now labelled optional.

  **Security note:** this makes the settings-write endpoint open to anyone who can
  reach it (rate-limited, DB-required). That's fine for a personal/educational
  deployment; if you need writes locked down, keep the previous behavior by reverting
  this change or re-adding the key check.

## [0.63.0] - 2026-08-23

### Added
- **Save-error dialog on Settings.** Any failed **Save settings** now raises a
  prominent modal explaining what went wrong — a rejected Export / API key
  (HTTP 401), validation problems (with the offending fields listed), a server
  error, a missing key, or an unreachable server — instead of only a small status
  line that's easy to miss. Successful saves are unchanged (no dialog; the status
  line and Status chips update).

### Fixed
- **Non-JSON error responses no longer surface as a confusing parse error.** The
  save handler now reads the response defensively (falling back to text when it
  isn't JSON), so an HTML 5xx page shows its real status/body in the error dialog.

## [0.62.0] - 2026-08-23

### Added
- **Separate Save button in Keys & status.** The Keys & status card gets its own
  **Save settings** button (with its own status line) so provider keys can be saved
  from there; the Export / API key card keeps its Save button too. Both trigger the
  same whole-page save, disable each other while a save is in flight, and refresh
  the Status chips.
- **API key generator.** The API access & rate limit card gains a **🔑 Generate**
  button that mints a strong random key (`sc_` + 32 url-safe random bytes) and a
  **Copy** button. Set the generated value as `STOCK_COMBER_API_KEY` in Vercel
  (and the GitHub Actions secret), then enter the same value in Export / API key to
  authorize saves. It's env-only — generating here doesn't store or activate it.

## [0.61.0] - 2026-08-23

### Changed
- **Settings: strategy thresholds moved into per-strategy Edit dialogs.** The six
  standalone threshold cards (Graham, Buffett, Piotroski, Greenblatt, Lynch,
  Net-Net) plus Custom criteria are gone from the page; the **Strategies** section
  is now a list — one row per strategy with an on/off toggle and an **✏️ Edit**
  button that opens that strategy's thresholds in a dialog. The fields stay in the
  DOM (moved in/out of the dialog), so **Save settings** still collects every value
  across all strategies. Deep-links like `/settings.html#sec-graham` now open the
  matching strategy dialog.
- **Export / API key gets its own section.** Moved out of the Keys & status
  provider rows into a dedicated **Export / API key** card that holds the key field,
  its status chip, and the **Save settings** / **Download as YAML** buttons.

### Fixed
- **A rejected Export / API key no longer keeps silently failing.** On an
  `invalid or missing API key` (HTTP 401) save, the page now clears the
  remembered key and the field and prompts you to re-enter the correct
  `STOCK_COMBER_API_KEY`, instead of reusing the stale wrong value on every retry.

## [0.60.0] - 2026-08-23

### Changed
- **Settings → Save gives live status feedback.** Clicking **Save settings** now
  disables the button and shows a **Saving…** state while the request is in flight,
  then reports **✓ Saved at HH:MM:SS — Status updated** and refreshes the
  per-provider **Status** chips from the save response (so a just-added key flips
  from "not set" to "configured" immediately). The button re-enables when done.

## [0.59.0] - 2026-08-23

### Changed
- **Settings save works without re-typing the Export / API key.** The key is
  write-only server-side (never sent back, even when it shows "configured"), so the
  field can't be pre-filled from the server. It's now remembered in the browser
  (localStorage) after you enter it once, and **Save** falls back to that remembered
  value when the field is left blank — so a blank-but-configured export key still
  saves. When nothing is remembered yet, the status line explains what to enter
  instead of showing a raw "invalid or missing API key" error.
- **Consolidated the Settings save controls.** Removed the sticky bottom bar's
  duplicate **Save to database** button (the Keys & status card's button already
  saves the whole page); its **Download as YAML** action moved up into the Keys &
  status card. The card's button is now labelled **Save settings** (it writes the
  whole page — keys, thresholds & preferences — to the database).

## [0.58.0] - 2026-08-23

### Changed
- **Settings → Keys & status redesigned into per-provider rows.** Each provider
  (Finnhub, Tiingo, Polygon.io) now has its own row showing its name, a status chip
  (configured / not set), and its write-only key field — instead of a chip cloud
  above three side-by-side inputs. The **Export / API key** (`STOCK_COMBER_API_KEY`)
  moved into this section as its own row (with a Database status row alongside), and a
  dedicated **Save keys** button now lives in the card, so keys can be saved without
  scrolling to the bottom bar. The bottom **Save to database** button still saves the
  whole form and reuses the same Export / API key.

## [0.57.0] - 2026-08-23

### Added
- **Sector column in the Full list.** Each result now carries its `sector` (from the
  universe catalog / Polygon.io–Finnhub enrichment), surfaced as a Full-list column
  (in the default set, after Score) that sorts, groups and exports like the others.
  `ScreenResult` gained a `sector` field; `attach_sectors` joins it from the catalog
  for the nightly report and live screens, and `/api/runs?results=all` (the Full
  list's primary source) joins it too, so it always reflects the latest enrichment.
  Blank for names not yet classified.
- **Shared navigation menu (☰) on every page.** A new `public/nav.js` injects a
  consistent slide-in menu on all sub-pages (About, Settings, Glossary, Strategies,
  Analytics, Backtest, History, Theses), matching the dashboard's drawer.

### Changed
- **Sub-page breadcrumbs removed.** The "← Dashboard · …" breadcrumb links under each
  sub-page title are gone (navigation now lives in the ☰ menu); a page's descriptive
  subtitle, where it had one, is kept.
- **History tab sections span the full page width.** The History cards now stack in a
  single full-width column instead of flowing into side-by-side columns on wide
  screens, giving the Activity / Upcoming / Searches tables the whole width.

## [0.56.0] - 2026-08-23

### Added
- **Market cap column in the Full list.** `compute_metrics` now includes
  `market_cap` (share price × shares outstanding — price from the latest quote,
  shares from the most recent SEC filing), exposed as a Full-list column (in the
  default set, after Price) and a custom-criteria target. Renders in the compact
  B/M format and is sortable, groupable and exportable like any other metric;
  blank when price or share count is unavailable.

### Changed
- **History tab: "Queued & running" and "Past runs" merged into one Activity
  timeline.** They overlapped — a finished queue item just becomes a run — so they
  are now a single card: active/failed deep-dive queue items pinned on top, then
  completed screens (nightly / saved jobs / manual searches) newest-first, with a
  Kind badge (🌙 Nightly / 🧮 job / 🔍 Manual, or the queue status). Finished queue
  items are omitted since each is already recorded as its run, removing the
  duplication. Searches keep their own card.

## [0.55.0] - 2026-08-23

### Added
- **🎲 Remix the nightly pool.** The Scheduled-report dialog's "What the next run will
  screen" preview gains a **Remix** button that re-draws a *different* well-spread
  stratified-random set from the whole market, without changing the run's date/hour.
  Each click yields a fresh alternative draw (seed offset by a large prime,
  `/api/universe?nightly=1&remix=N`); **↻ Refresh** returns to the exact pool the next
  scheduled run will screen. "Screen all" on a remixed preview screens the shown set,
  so you can hand-run a different random slice now. The preview also shows a **spread
  summary** (how many sectors / market-cap sizes the pool spans).
- **Upcoming scheduled jobs in History.** The History tab gains an **Upcoming scheduled
  jobs** card listing what fires at the next scheduled run — the nightly "hidden gems"
  screen plus every saved custom job — each with what it screens, its strategies, and
  the next run time (or a note when the schedule is off).

### Changed
- **Scheduled-report dialog copy refreshed** to reflect the current (v0.53+) behavior:
  each run draws a seeded stratified-random set across the whole market spanning
  sectors, market-cap sizes and volume sizes, sized by Polygon.io or Finnhub
  enrichment. The stale "built from Finnhub enrichment + the seed list" empty-state
  text is updated accordingly.

## [0.54.0] - 2026-08-23

### Added
- **Optional Polygon.io universe enrichment.** Store a Polygon.io API key (settings
  page, or the `POLYGON_API_KEY` env var) to classify nightly candidate names by
  **sector, market cap and volume** — the signals the seeded stratified pick
  (v0.53.0) needs to span sizes. New `datasources/polygon.py` (`PolygonSource`)
  reads Ticker Details v3 for market cap / SIC sector / name / exchange / locale and
  the previous-close endpoint for a volume signal, exposing the same
  `fetch_profile(ticker)` contract as Finnhub. When a Polygon key is set it is
  **preferred over Finnhub** as the nightly enricher, so a Polygon key alone is
  enough to classify by size even without a Finnhub key.
- **Free-tier rate limiting (5 calls/min).** The source throttles to a minimum
  interval between calls (`data.polygon_min_interval`, default **12s** = 5/min) and
  trips a circuit breaker after repeated HTTP 429s so a run doesn't burn time on
  guaranteed rejections. `data.polygon_enrich_volume` (default on) toggles the
  second (volume) call per name. The key is sent only in the `Authorization: Bearer`
  header — never the URL, cache key, or a log line — and is env/DB write-only,
  redacted from the settings API like the Finnhub and Tiingo keys.

## [0.53.0] - 2026-08-23

### Changed
- **Nightly universe is now a seeded stratified-random sample across the whole market.** The pick used
  to be a deterministic *alphabetical* window rotated by time over a ~67-name seed list — so it didn't
  span market-cap or volume sizes and wasn't random. Now `build_nightly` takes a **stratified random
  sample** that spans **sectors × market-cap tiers × volume tiers** (`_stratified_pick`), seeded by the
  run's rotation ordinal so it's **different every run (e.g. every 6h) yet reproducible** for the
  dashboard preview. Classified names (known sector/cap/volume) are preferred; unclassified names are
  backfill only. Tier edges are configurable (`universe.nightly.mcap_tier_edges`, `volume_tier_edges`).
- **Candidate pool widened to the whole market.** With `universe.nightly.include_sec_universe` (default
  on), the full **SEC ticker list** (thousands of names) joins the pool; `build_nightly` accepts a
  `sec` source (the scheduled run passes it). Unclassified names are steadily filled in (sector / market
  cap / volume) by the rotating Finnhub enrichment over time — so coverage grows toward the whole
  market. (Classifying by cap/volume needs a `FINNHUB_API_KEY`; without one, the sample spans sectors
  from the seed only.)

### Notes
- The dashboard "next run" preview stays lightweight (it doesn't pull the full SEC list), so it
  reproduces the run's stratified pick over the already-classified pool; the live run additionally
  reaches unclassified SEC names as backfill. The legacy `_diversify` helper is retained (still tested)
  but no longer drives the pick.

[0.53.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.53.0

## [0.52.0] - 2026-08-23

### Added
- **Saved custom jobs now run on the schedule.** Previously the scheduled workflow only ran the
  nightly "hidden gems" screen (+ thesis re-check); saved custom jobs were stored but only ran when
  you clicked *Run now*. New `stock-comber run-jobs` CLI command runs every saved job (its
  tickers + strategies + custom criteria, mirroring the on-demand screen path) and stores each as its
  own run, tagged `meta={"source":"schedule","job":<name>}`. It's wired into `screen.yml` right after
  the nightly screen, gated on the same schedule.
- **History → Past runs shows a "Source" column** — the job name for a custom-job run, "Scheduled"
  for the nightly screen, or "Manual" for an on-demand analysis. `storage.list_runs` now returns each
  run's `meta`.

[0.52.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.52.0

## [0.51.0] - 2026-08-23

### Fixed
- **Scheduled screen no longer silently skips its slot.** The gate required a GitHub Actions
  heartbeat to land inside the exact minute of a scheduled slot, but GitHub throttles the `*/5`
  cron hard (often firing only every 20–40 min), so it routinely missed the window and the run was
  skipped — the workflow went green having done nothing, and no scheduled run had persisted for days.
  `schedule.should_run_now` is now **catch-up**: it fires on the first heartbeat *at or after* a
  scheduled slot and de-duplicates on the last scheduled run so a slot runs exactly once even when the
  triggering heartbeat is late. Scheduled runs are tagged `meta.source="schedule"` and the gate reads
  the last such run via new `storage.last_scheduled_run_at()` (so a manual analysis doesn't count as
  the schedule having fired). `should_run_now(stored, now, last_run=None)` gains the `last_run` arg.

[0.51.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.51.0

## [0.50.2] - 2026-08-23

### Fixed
- **History tab now refreshes every time it's opened.** It used to load once per page session and then
  serve that first snapshot (`histLoaded` guard), so runs/jobs/searches created *after* the first view
  didn't appear until you hit ↻ Refresh or reloaded — e.g. today's nightly run or a just-queued
  analysis looked missing. Switching to the History tab now always re-fetches. (The live queue poll
  while something is running is unchanged.)

[0.50.2]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.50.2

## [0.50.1] - 2026-08-23

### Fixed
- **Full list is now scrollable side-to-side from the top.** The wide table's only horizontal
  scrollbar sat at the bottom of a long (hundreds-of-rows) table, so reaching it meant scrolling all
  the way down. Added a slim horizontal scrollbar mirrored **above** the table, synced both ways with
  the table's own scroll; it appears only when the columns overflow and tracks column/width changes
  and window resizes.

[0.50.1]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.50.1

## [0.50.0] - 2026-08-23

### Added
- **"Entry zone" column on the Full list.** A new sortable/groupable column shows each row's value
  entry zone as a `low–high` range, computed client-side from the row's own figures — the Graham fair
  value discounted by a base margin of safety, nudged by the backtest edge. It mirrors the metrics-only
  path of the server's `entry.py`; because Full-list rows carry no news sentiment or intraday volume,
  those signals are omitted (the band stays at its 5% default). Included in CSV export; shows `—` when
  a row has no Graham fair value. On by default for new sessions (toggle it in the **Columns** menu if
  you have saved column preferences). The fully-transparent zone — which also factors sentiment and
  volume velocity, with a per-input breakdown — remains in the deep-dive analysis dialog. Not a price
  target or investment advice.

[0.50.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.50.0

## [0.49.1] - 2026-08-23

### Fixed
- **Grouping the Full list by Ticker no longer looks blank (real fix).** The Full list is deduped per
  **(ticker, strategy)**, so a ticker has several rows (one per strategy) — grouping by Ticker
  therefore makes multi-member groups, and those were rendering **collapsed by default**, hiding
  every data row. Groups now render **expanded by default** (data always visible); clicking a group
  header collapses it, and a single-row group shows its row with no toggle. Supersedes the v0.45.2
  singleton-only fix, which wrongly assumed one row per ticker.

[0.49.1]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.49.1

## [0.49.0] - 2026-08-23

### Added
- **Illustrative "value entry zone" in the deep-dive analysis.** A new `stock_comber/entry.py`
  (`suggest_entry_zone`) computes a transparent reference entry range for a full analysis: it anchors
  on the Graham fair value, applies a base margin of safety (default 25%), then nudges that discount —
  in percentage points — by the **backtest edge** (more historical edge → less discount), **news
  sentiment** (positive tone → less discount), and **volume velocity** (heavy recent volume vs.
  average → more discount and a wider band). Returns a low/mid/high zone, the final margin of safety,
  a confidence label (from how many signals were available), whether the current price sits
  below/within/above the zone, and a full per-factor breakdown so the number is auditable. Surfaced
  as a "Value entry zone" card in the analysis dialog (`/api/analyze` gains an `entry_zone` field).
  Knobs live under `config.entry`.

### Notes
- This is explicitly **not a price target and not investment advice** — it's a deterministic
  margin-of-safety reference over public fundamentals, carrying the same educational caveat as the
  rest of the app, and it degrades gracefully (no Graham fair value → no zone, with the reason shown).
  Scoped to the deep-dive analysis only; the Full list is unchanged.

[0.49.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.49.0

## [0.48.0] - 2026-08-22

### Added
- **Opt-in nightly digest as an RSS feed.** A new `rss` output format (`report.stream_rss`) emits an
  RSS 2.0 feed of the passing "hidden gems" from the latest nightly run. The scheduled workflow
  publishes it at **`/feed.xml`**, and the dashboard links it (a `<link rel="alternate">` in the head
  plus a footer link) so any reader can subscribe. Each item carries the ticker, company, strategy,
  score, and key metrics (price, P/E, backtest edge) with the standard "not investment advice"
  caveat. Feed links use a configurable `output.site_url` (defaults to the project homepage). Chosen
  over an email digest deliberately: RSS is a **static, no-PII** feed — no subscriber list, no
  unsubscribe flow, no mail-provider secret, and no new serverless function (we stay at the 12-cap).
  Streamed item-by-item and fully XML-escaped.

[0.48.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.48.0

## [0.47.0] - 2026-08-22

### Changed
- **Backtest price history now routes through Tiingo when a key is configured.** New
  `datasources.make_history_source(cfg, …)` returns a `TiingoSource` (dividend/split-**adjusted**
  closes) when `data.tiingo_api_key` / `TIINGO_API_KEY` is set, else the free `YahooSource` — both
  expose an identical `fetch_history(ticker, years) → {year: close}`. Wired into all three history
  call sites: the nightly per-name backtest edge (`cli._attach_backtest_edge`, per-worker-thread),
  the deep-dive analysis backtest (`api/analyze.py`), and the `/api/backtest` endpoint. With no key,
  history stays on Yahoo exactly as before. This completes the licensed-provider migration started in
  v0.46.0 (quotes) — Tiingo now serves both quotes and backtest history.

[0.47.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.47.0

## [0.46.0] - 2026-08-22

### Added
- **Tiingo licensed price provider.** New `datasources/tiingo.py` (`TiingoSource`) fetches the latest
  end-of-day price + volume and year-end **dividend/split-adjusted** history from
  [Tiingo](https://www.tiingo.com/), a licensed provider with a real terms-of-service and SLA — unlike
  the unofficial Yahoo endpoint. Enabled only when a key is configured (`config.data.tiingo_api_key`
  or the `TIINGO_API_KEY` env var); when present it becomes the **primary** price source ahead of the
  free Yahoo → Stooq → Finnhub chain, so screening quotes come from a licensed feed while the free
  sources stay as resilient fallbacks. With no key, the chain is byte-for-byte unchanged.
- **Store the Tiingo key in Settings.** The Settings page gained a write-only Tiingo key field and a
  "Tiingo" chip in Keys & status, mirroring the Finnhub key handling.

### Security
- The Tiingo key is a **secret**: it travels only in the request `Authorization` header (never the
  URL, the cache key, or a log line), is redacted by the settings API (`_SECRET_PATHS`), and is
  reported to the browser only as a boolean. Covered by `tests/test_secrets_leak.py` and
  `tests/test_tiingo.py` (asserts the key never appears in the request URL/params).

### Notes
- Scope is the **price/quote chain** (what screening and the Full list use). `TiingoSource` also
  implements `fetch_history`; routing the nightly/deep-dive backtest through it (currently Yahoo) is
  a scoped follow-up so the threaded history path stays untouched here.

[0.46.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.46.0

## [0.45.2] - 2026-08-22

### Fixed
- **Grouping the Full list by Ticker no longer shows a blank table.** The Full list is deduped to
  one row per name, so grouping by Ticker (or any all-unique column) produced only single-member
  groups — all collapsed by default, hiding the one row each. Single-member groups now always
  render their row and drop the expand toggle, so the data is never hidden behind a click.
  Multi-member groups (e.g. by Strategy or Passing) still collapse by default as before.

[0.45.2]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.45.2

## [0.45.1] - 2026-08-22

### Changed
- **`mypy` is now an enforced (blocking) CI gate** for the `stock_comber` package. The package
  type-checks clean and the `typecheck` job no longer swallows failures, so any *new* type error
  fails CI. Cleared the existing findings with real fixes (implicit-`Optional` defaults on
  `apiguard.guard`/`_MemoryLimiter.hit`, a `None`-narrowing list comp in the Buffett FCF check
  and the news-sentiment call, an explicit `Optional[Company]` in `screen_ticker`, and clearer
  tuple unpacking in the nightly backtest loop). The config stays lenient (untyped bodies
  allowed), so this gates regressions without a full annotation sweep; `api/` handlers and
  `tests/` remain out of scope. `mypy` added to the `dev` extra. No runtime behavior change.

[0.45.1]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.45.1

## [0.45.0] - 2026-08-22

### Added
- **Trailing-twelve-month (TTM) figures.** `sec_edgar.extract_ttm` rolls a full fiscal year
  forward by the latest interim results — **last full fiscal year + current year-to-date −
  prior-year same year-to-date** — for revenue, net income, and operating cash flow. All periods
  are matched by their actual **dates** (not calendar-year labels), so companies with off-calendar
  fiscal years roll forward correctly. Attached to `Company.ttm` and surfaced as optional
  **TTM revenue / TTM net income** columns; `None` when the roll-forward components aren't all
  present. Annual-based strategy scoring is unchanged.
- **Group the Full list by Ticker.** Added a *Ticker* option to the Group-by dropdown, so a
  company's per-strategy rows collapse under one expandable group.

[0.45.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.45.0

## [0.44.0] - 2026-08-22

### Added
- **Group the Full list by any column.** A new **Group by** dropdown groups the table by a chosen
  column (Strategy, Pass, Last analyzed, any metric, …). Grouped rows collapse under a header
  showing the group value and member count; click a group's **▸ / ▾** to expand or collapse it.
  Groups appear in the current sort order and members sort within each group. The choice is
  remembered across refreshes (`sc_group`). Frontend-only.

[0.44.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.44.0

## [0.43.0] - 2026-08-22

### Added
- **SEC 10-Q quarterly fundamentals.** `extract_quarters` reduces the same EDGAR companyfacts
  document to the latest reported quarter — the quarter's own 3-month revenue, net income, and
  diluted EPS, plus the balance sheet as of quarter end — attached to `Company.quarters`
  (`QuarterFacts`). Surfaced as fresher, pickable columns **Qtr revenue / Qtr net income /
  Qtr EPS / Qtr current ratio** (`q_*` metrics) and a **"latest 10-Q &lt;date&gt;"** line in the
  deep-dive dialog. The annual-based strategy scoring is **unchanged** — this is a fresher read,
  not a new pass/fail input. (TTM roll-forward remains a documented follow-up.)

[0.43.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.43.0

## [0.42.3] - 2026-08-22

### Added
- **"Last analyzed" column on the Full list.** Shows the date of the most recent screening run
  that produced each row (from the stored run's timestamp), sortable like any other column and
  included in the CSV/JSON export. Rows not drawn from a stored run show "—". On by default;
  toggle it from the Columns menu. Frontend-only.

[0.42.3]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.42.3

## [0.42.2] - 2026-08-22

### Added
- **The active dashboard tab is remembered across page refreshes.** `showTab` persists the
  current tab (Full list / Jobs / History / API) to `localStorage` (`sc_tab`), and the page
  restores it on load — falling back to the Full-list landing when nothing (or an unrecognized
  value) is stored. Frontend-only.

[0.42.2]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.42.2

## [0.42.1] - 2026-08-22

### Security
- **Content-Security-Policy.** Every response now carries a hardened, same-origin CSP
  (`vercel.json`): `default-src 'self'` with external script/connect/frame/object/base-uri all
  blocked, `form-action 'self'`, `frame-ancestors 'none'`, and `img-src 'self' data: https:` so
  external company logos still load. `script-src`/`style-src` keep `'unsafe-inline'` — required
  for a static, inline-heavy SPA served from the CDN (no request passes through a server to mint
  a per-request nonce); no `'unsafe-eval'` is granted. Validated with Playwright (0 violations,
  0 page errors; dialogs, theme toggle, and the logo path all work). A nonce/hash-strict policy
  that drops `'unsafe-inline'` is tracked in `TODO.md` as a larger follow-up (edge middleware or
  a build-step externalization of all inline JS/CSS + inline `style=`/`onerror`).

[0.42.1]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.42.1

## [0.42.0] - 2026-08-22

### Added
- **`PRIVACY.md`** — documents that the app collects no personal data, that secrets are
  write-only (only key fingerprints and coarse IPs are logged, for rate limiting), and the
  obligations any future email-digest feature would carry.
- **`docs/SCALING.md`** — the 12-serverless-function Hobby cap, the other Hobby limits, and the
  concrete triggers that justify a Vercel Pro upgrade (plus cheaper alternatives to try first).
- **README "Why Stock-Comber"** section leading with the three differentiators: multi-lens
  value consensus, a backtested edge per pick, and the nightly "hidden gems" engine.
- **`docs/DATASOURCES.md`** ToS-review summary table (per-provider permitted use, redistribution
  limits, risk, and action) alongside the existing source-swap procedure.

### CI / tooling
- Added a **`pip-audit`** dependency-vulnerability job and a lenient, non-blocking **`mypy`**
  type-check job to `ci.yml`, a `[tool.mypy]` config, and **`.github/dependabot.yml`** for the
  pip and github-actions ecosystems. Both new CI jobs are informational for now (`|| true`),
  to be ratcheted stricter over time.

### Fixed (post-update review)
- **HTML reports now escape** ticker/company/strategy values, so names like "AT&T" or any
  stray angle bracket can't break the markup or inject content into the served report.
- **`write_reports` is now atomic** — it streams to a temp file and `os.replace`s it into place,
  so a mid-render error can't leave a truncated report or a `latest.*` out of sync.
- **Nightly backtest fetches use a per-thread `YahooSource`** (thread-local), since
  `requests.Session` isn't guaranteed thread-safe under the bounded worker pool.
- **`Screener.iter_results` resets `last_companies`** per call (matching `run()`), preventing
  stale-company accumulation across successive streaming calls.
- **Rate-limiter `remaining`** is consistent between the DB and in-memory-fallback paths (the
  in-flight request is no longer double-counted in the degraded path).

[0.42.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.42.0

## [0.41.0] - 2026-08-22

### Added
- **First-run welcome.** A dismissible note on the dashboard explains what Stock-Comber is
  (a research shortlist, not investment advice) and links to the About and Glossary pages;
  the dismissal is remembered per browser.
- **"Not investment advice" footers** added to the Settings and Thesis sub-pages (the two that
  lacked the caveat the other pages already carried).

### Accessibility
- **Modal focus management.** The analysis dialog, job dialog, and nav drawer now share a
  focus-trap layer: focus moves into the dialog on open, Tab / Shift-Tab cycle within it,
  **Escape** closes the top-most dialog, and focus returns to the element that opened it.
- **Keyboard tab navigation.** The view tabs (Full list / Jobs / History / API) respond to
  ←/→/↑/↓ and Home/End.
- Verified at 375px width — the dashboard and sub-pages have no horizontal body overflow.

[0.41.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.41.0

## [0.40.0] - 2026-08-22

### Performance
- **Concurrent nightly backtest fetches.** The nightly "hidden gems" backtest-edge step now
  fetches per-name price histories on a small bounded thread pool
  (`data.backtest_fetch_workers`, default 4, clamped 1–16; set 1 for the old serial behaviour),
  cutting wall-clock while staying polite to the free price endpoint. Per-ticker failures stay
  isolated.
- **Streaming report writers.** CSV and HTML reports are now written row-by-row straight to the
  file (`stream_csv` / `stream_html`); `write_reports` streams the dated file and copies it to
  `latest` at the filesystem level, so a large universe's report is never buffered in memory
  twice. The string renderers (`to_csv` / `to_html`) are unchanged wrappers over the streamers.
- **Bounded-memory screen streaming.** New `Screener.iter_results()` + a `retain_companies`
  flag let a caller stream per-ticker results without accumulating every `Company`/`AnnualFacts`
  (peak memory O(1) in universe size); `run()` keeps the buffered, ranked, persistence-friendly
  default. The CLI screen releases the retained companies right after persistence so report
  rendering doesn't hold them.

[0.40.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.40.0

## [0.39.0] - 2026-08-22

### Changed
- **In-process settings cache.** The settings singleton — read on nearly every request — is
  now served from a short-lived (default 30s, `STOCK_COMBER_SETTINGS_TTL`) in-process cache
  keyed by DSN, refreshed immediately on save and returned as a copy so callers can't corrupt
  it. Removes a database round-trip from the per-request hot path on warm serverless instances.
- **Pooled connection preference.** `resolve_dsn` now prefers `STOCK_COMBER_DATABASE_URL_POOLED`
  when set (point it at Neon's PgBouncer `-pooler` host) so per-invocation connects don't
  exhaust direct connections under burst; falls back to the existing variables unchanged.
- **Timezone-aware datetimes.** The last `datetime.utcnow()` (`screener.resolve_universe`) is
  now `datetime.now(timezone.utc)`.

### Performance
- Added a covering index `idx_results_run_ticker (run_id, ticker)` so the nightly cooldown
  lookup (`recently_screened`) and the Full-list DISTINCT ON stay off a full table scan.

### Observability
- `GET /api/runs?audit=1` now returns `rate_limit_degraded` — how often the rate limiter has
  fallen back to its in-memory floor — so a degrading database audit path is visible rather
  than looking like "no rate limiting."

[0.39.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.39.0

## [0.38.0] - 2026-08-22

### Security
- **In-memory fallback rate limiter.** The shared API guard (`apiguard.guard`) now falls back
  to a bounded, per-warm-instance sliding-window limiter when the database rate-limit count is
  unavailable, so a DB outage can no longer disable rate limiting entirely (it fails open only
  down to a floor, not off). A `degraded_count()` and a warning log make the degradation
  visible. Keyless (anonymous) requests are bucketed by client IP under every scope so one
  flood can't exhaust a shared bucket.
- **Strict ticker validation (SSRF/path-injection guard).** New `stock_comber/validation.py`
  is the single source of truth for valid symbols (`^[A-Z][A-Z0-9.\-]{0,9}$`) and is enforced
  in the screener and defensively in the Yahoo and SEC-EDGAR data sources *before* any ticker
  is interpolated into an upstream URL.
- **Security headers** are now sent for every response via `vercel.json`:
  `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`,
  `Permissions-Policy`, `Strict-Transport-Security`, and `Cross-Origin-Opener-Policy`.
- **Secret-leak regression test** (`tests/test_secrets_leak.py`) locks in that the settings
  endpoint returns only booleans for configured keys — never the Finnhub key, database URL,
  or export key.

### Added
- **"Not investment advice" disclaimer in the UI** — a persistent page footer on the dashboard
  and a disclaimer line at the foot of the stock-analysis dialog, so the caveat is visible at
  the point of decision (previously only in generated reports).

[0.38.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.38.0

## [0.37.2] - 2026-08-22

### Added
- **Project documentation for contributors and AI agents.** New `ARCHITECTURE.md` (codebase
  map, the 12-serverless-function cap, module index, theming/config/secrets contracts),
  `AGENTS.md` (the standing per-feature release process, hard constraints, and hard-won
  gotchas), `docs/DATASOURCES.md` (each upstream provider, its endpoints, terms-of-service
  posture, and the source-swap procedure), and a prioritized `TODO.md` distilled from a
  multi-perspective review (security, reliability, memory/scale, UX, product). Documentation
  only — no code or behavior changes.

[0.37.2]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.37.2

## [0.37.1] - 2026-08-22

### Added
- **Explanatory tooltips on every metric.** Hovering a results-table column header (now
  dotted-underlined) or any value cell shows a plain-language explanation of what the metric
  measures and why it matters as an indicator — for all columns (P/E, ROE, margins,
  liquidity, health score, backtest edge, etc.). The deep-dive detail modal's Key-metrics
  tiles get the same tooltips. Frontend-only.

[0.37.1]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.37.1

## [0.37.0] - 2026-08-22

### Added
- **Backtest edge in the nightly report.** The nightly "hidden gems" run now computes a
  per-name **backtest edge** — the mean, across value lenses, of each lens's edge (avg
  next-year return after a PASS minus after a fail) — and attaches it as `backtest_edge_pct`.
  It shows as a default **"Backtest edge %"** column in the dashboard's Full list and in the
  generated CSV/Markdown/HTML reports. On by default; toggle at **Settings → Analysis →
  "Show a backtest edge in the nightly report"** (`data.backtest_in_nightly`). One extra
  year-end price-history fetch per name; failures are skipped and never sink the run.
  (Existing saved column layouts are unchanged — reset columns to pick up the new default.)

[0.37.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.37.0

## [0.36.0] - 2026-08-22

### Added
- **Backtest folded into the analysis report (on by default).** A full deep-dive analysis
  now also runs a per-strategy backtest and shows it inline in the report — for each value
  lens: PASS-years, average next-year return after a PASS, the **edge** (avg return after a
  PASS minus after a fail, colored), and the PASS hit-rate — with a link to the full
  backtest. `GET /api/analyze` returns a new `backtest` object.
- **Settings toggle.** A new **Settings → Analysis → “Run a backtest in each analysis”**
  switch (`data.backtest_on_analysis`, default on) turns it off to skip the extra
  price-history fetch. The backtest never blocks or fails the analysis.

[0.36.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.36.0

## [0.35.1] - 2026-08-22

### Added
- **"Next runs" list in the schedule dialog.** The Scheduled report dialog now shows the
  next five fire times for the schedule you're editing (with a relative countdown for each),
  updating live as you change the frequency, interval, time, or days — so a sub-daily cadence
  is easy to sanity-check before saving. Client-side only (reuses the cron matcher).

[0.35.1]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.35.1

## [0.35.0] - 2026-08-22

### Added
- **Sub-daily schedules ("every N hours").** The Scheduled report dialog now has a
  **Frequency** control: *Once a day* (as before) or *Every N hours* (1/2/3/4/6/8/12h),
  which saves an `M */N * * DOW` cron. The hosted 5-minute heartbeat already honors full
  cron, so these fire down to 5-minute resolution.
- **Per-run universe rotation.** The nightly rotation seed now advances **every hour**
  (`schedule.rotation_tick`), so a shorter-than-daily schedule screens *fresh* names on each
  run instead of repeating the same day's pool. The "what the next run will screen" preview
  passes the next run's hour (`/api/universe?nightly=1&hour=…`) so it matches what will
  actually run. Combined with the 90-day cooldown, frequent runs now spread coverage rather
  than churn.

[0.35.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.35.0

## [0.34.1] - 2026-08-22

### Added
- **Cooldown status in the next-run preview.** The Scheduled report dialog's "what the next
  run will screen" preview now shows the active re-analysis cooldown — the window in days
  and how many recently-screened stocks are being held back (hover to see the tickers), with
  a reminder that manual analyses are exempt. `GET /api/universe?nightly=1` now returns
  `cooldown_days`, `on_cooldown_count`, and a capped `on_cooldown` sample.

[0.34.1]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.34.1

## [0.34.0] - 2026-08-22

### Added
- **Nightly re-analysis cooldown.** The scheduled "hidden gems" run now skips any stock it
  already screened within a configurable window (default **90 days**), so the same names
  aren't re-analyzed every few nights and coverage spreads to fresh candidates. Manual
  analyses are exempt — they can be run anytime and never count toward the cooldown.
  Backed by `PostgresStorage.recently_screened(days)` (scheduled runs only — `manual`/`queue`
  runs are excluded) and applied in `build_nightly`; the "what the next run will screen"
  preview reflects it too. New setting `universe.nightly.reanalyze_cooldown_days` (0 = off),
  editable under **Settings → nightly universe**. If every eligible name is on cooldown, the
  run falls back to the unfiltered pool rather than producing an empty report.

[0.34.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.34.0

## [0.33.2] - 2026-08-22

### Added
- **Theme toggle on every sub-page.** Each sub-page (Settings, About, Definitions,
  Strategies, Analytics, Backtest, Theses) now has a small floating theme button
  (top-right) that cycles **System → Light → Dark**, sharing the same saved preference as
  the dashboard — so you can switch themes from anywhere, not just the dashboard menu.

[0.33.2]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.33.2

## [0.33.1] - 2026-08-22

### Fixed
- **Activity banner really closes now.** The banner's `.banner { display:flex }` class rule
  was overriding the `[hidden]` attribute, so `hideBanner()` set `hidden` but the banner
  stayed visible — it never actually closed (and briefly showed on load). Added
  `.banner[hidden] { display:none }`, so tap-to-dismiss, the auto-hide, and dialog-open all
  hide it as intended.

### Changed
- **Theme preference carries across pages.** The dark/light choice from the dashboard menu
  now applies to every sub-page too (Settings, About, Definitions, Strategies, Analytics,
  Backtest, Theses): each honors the saved `data-theme` (applied before first paint) while
  "System" still follows the OS.

[0.33.1]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.33.1

## [0.33.0] - 2026-08-22

### Added
- **Dark / light theme toggle in the menu.** The ☰ menu now has a theme control that
  cycles **System → Light → Dark**; the choice is saved (localStorage) and applied before
  first paint on reload, so there's no flash. "System" follows the OS preference. Built on
  a `data-theme` override layered over the existing `prefers-color-scheme` palette.

### Fixed
- **Activity banner could look "stuck analyzing."** The top banner now always auto-hides
  (a 45s safety ceiling for in-flight work, 4.5s for queued toasts) and can be dismissed by
  tapping it, so a slow or hung request can never leave it showing indefinitely.

[0.33.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.33.0

## [0.32.3] - 2026-08-22

### Fixed
- **Analysis dialog close button hidden behind the banner.** The "Analyzing…" activity
  banner could overlap the ✕ that closes the stock-analysis dialog (notably on mobile).
  The banner is now dismissed the moment the dialog opens, and the dialog overlay renders
  above the banner (raised z-index) as a safety net, so the ✕ is always visible and
  tappable.

[0.32.3]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.32.3

## [0.32.2] - 2026-08-22

### Changed
- **Responsive History tab.** The History cards (Queued & running, Past runs, Searches)
  now flow into multiple columns on wide screens and collapse to a single column on
  narrow ones (`auto-fit` grid), so the tab uses the available width instead of three
  stacked full-width cards. No horizontal overflow at any width.

[0.32.2]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.32.2

## [0.32.1] - 2026-08-22

### Added
- **Rate-limit indicator on the API tab.** The API tab now shows a live indicator of the
  caller's current standing against the configured rate limit — used / limit, a colored
  usage meter (green → amber → red), requests remaining in the window, and the bucket
  scope. It also clearly reflects the "limiting off" and "no database" states.
  `GET /api/runs?audit=1` now returns a `rate_limit` block (limit / remaining / scope /
  retry_after) for the requesting client.

[0.32.1]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.32.1

## [0.32.0] - 2026-08-22

### Added
- **API access / audit log.** Every API request is now recorded in a new `api_audit`
  table — endpoint, method, resulting status, timestamp, and a **non-secret** client id
  (IP, or a short SHA-256 fingerprint of the API key; the key itself is never stored). A
  shared `stock_comber/apiguard.py` guard is wired into all 12 serverless handlers. View
  it on the dashboard's **API tab** (filterable by endpoint) or via
  `GET /api/runs?audit=1[&endpoint=…]`.
- **Configurable rate limit.** A per-client sliding-window rate limit (default 120
  requests / 60s, bucketed by IP) returns HTTP `429` when exceeded and logs the rejection.
  Tune it under **Settings → API access & rate limit**: toggle enforcement, set
  max-requests/window, and choose the bucket (`ip` / `key` / `global`). New config block
  `config.api` with validation.

### Notes
- Both features are backed by Postgres and are active only when a database is configured;
  the guard **fails open** (never blocks or errors the API) if logging/limiting hits a
  problem. No new serverless function — the audit view reuses `/api/runs` and the guard is
  a shared library, so the deployment stays within the 12-function cap.

[0.32.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.32.0

## [0.31.0] - 2026-08-21

### Added
- **Click a History row to open its full analysis.** In the History tab, rows in the
  **Queued & running** list (and single-ticker rows in **Searches**) are now clickable —
  clicking one opens that ticker's full deep-dive dialog (all six lenses + news &
  sentiment), fetched via `/api/analyze`. Multi-ticker searches and run summaries stay
  non-clickable.

### Changed
- **History list is more responsive.** Clickable rows get a clear hover/underline
  affordance and active (queued/processing) rows are dimmed, and the queue now
  auto-refreshes every ~12s while anything is still queued or running (stopping on its own
  once idle or when you leave the tab), so finished analyses appear without a manual refresh.

[0.31.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.31.0

## [0.30.3] - 2026-08-21

### Added
- **`avg_volume` in the generated nightly reports.** The CSV, Markdown and HTML report
  renderers now include an average-daily-volume column, so the nightly "hidden gems"
  report shows each pick's liquidity. (The JSON report already carried every metric.)

[0.30.3]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.30.3

## [0.30.2] - 2026-08-21

### Changed
- **`dollar_volume` is now a default results column.** The average-daily-dollar-volume
  liquidity metric joins `avg_volume` in the out-of-the-box results table. (Existing saved
  column layouts are unchanged; reset columns to pick up the new default.)

[0.30.2]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.30.2

## [0.30.1] - 2026-08-21

### Changed
- **`avg_volume` is now a default results column.** The average-daily-volume metric
  (added in 0.30.0) is shown out of the box in the results table, so liquidity is visible
  without opening the column picker. (Existing saved column layouts are unchanged; reset
  columns to pick up the new default.)

[0.30.1]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.30.1

## [0.30.0] - 2026-08-21

### Added
- **Volume / liquidity custom metrics.** Two new metrics are now computed for every
  screened company and available as custom-criterion targets:
  - `avg_volume` — average daily share volume (Finnhub's smoothed 3-month/10-day figure
    on enriched analyses, otherwise the latest day's volume from the price quote).
  - `dollar_volume` — average daily **dollar** volume (price × average share volume), the
    standard liquidity gauge. Screen out thinly-traded names with e.g.
    `dollar_volume >= 5000000`.
  Volume is parsed from the existing Yahoo price fetch (`Quote.volume`), so the live
  screen picks it up with no new API calls or serverless functions. Both metrics appear
  in the custom-criteria builders (dashboard, Settings, Thesis), the results-table column
  picker, and the glossary.

[0.30.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.30.0

## [0.29.2] - 2026-08-21

### Added
- **Screen the whole next-run pool at once.** The Scheduled report dialog's next-run
  preview now has a **"▶ Screen all N"** button that runs a live fundamentals screen
  over the entire (capped) nightly pool in one shot, using the nightly run's own
  configured strategies, and drops the results into the Jobs-tab results table. Tapping
  a single ticker still opens its full deep-dive. Capped at 40 tickers per batch to stay
  under the serverless time limit; no new function (still 12).

[0.29.2]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.29.2

## [0.29.1] - 2026-08-21

### Added
- **Deep-dive preview from the next-run list.** In the Scheduled report dialog's
  "what the next run will screen" preview, each ticker is now clickable — tapping one
  closes the dialog and opens that stock's full deep-dive analysis (all six lenses +
  news &amp; sentiment), so you can preview any candidate before the nightly run.

[0.29.1]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.29.1

## [0.29.0] - 2026-08-21

### Added
- **Preview what the next scheduled run will analyze.** The Scheduled report dialog
  now shows the capped, sector-diversified, rotated ticker pool the next nightly run
  will screen (for the next run's date), as a scrollable list of tickers with their
  sector on hover. Backed by `GET /api/universe?nightly=1[&ordinal=N]` (reuses the
  existing function — still 12), which runs the real nightly universe selection with
  no Finnhub calls.
- **"Why it didn't pass" in the expanded stock view.** The detail modal now leads
  with a dedicated section listing only the failed criteria, each with a plain
  explanation — the rule plus its actual-vs-target values (e.g. "Return on equity
  above 15.0% — actual 12 vs target 15"). The full criteria list still follows.

[0.29.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.29.0

## [0.28.0] - 2026-08-21

### Added
- **See & fine-tune the scheduled report's strategies.** The Scheduled report
  card/dialog (Jobs tab) now shows which strategies the nightly run uses; the
  overview summary lists them, and the schedule dialog renders them as chips that
  deep-link to their threshold editors in Settings (e.g. Buffett's min ROE,
  Graham's max P/E), plus an "edit all in Settings" link. Settings' strategy cards
  gained anchor ids (`#sec-graham`, `#sec-buffett`, …) for the deep links.

### Notes
- The full parameter editor already lived on the **Settings** page (☰ menu →
  Settings): the strategies checklist, every Graham/Buffett/Piotroski/Greenblatt/
  Lynch/Net-Net threshold, the nightly-universe knobs, and custom criteria — all
  saved to the database that drives the nightly screen. This change makes it
  discoverable and editable straight from the Scheduled report.

[0.28.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.28.0

## [0.27.1] - 2026-08-21

### Added
- **In-dialog job results preview.** Running a custom job with **▶ Run now** now
  shows a compact results preview inside the dialog (top rows by health, with a
  result/passing summary) instead of closing it, plus an **Open full results →**
  button that switches to the full table. Running a saved job from its card still
  goes straight to the table.

[0.27.1]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.27.1

## [0.27.0] - 2026-08-21

### Changed
- **Redesigned the Jobs tab.** It's now a clean overview of the three job types —
  Scheduled report, Custom jobs, Manual search — each a card with an action button.
  Job parameters have moved into **dialog windows**: **Configure** opens the schedule
  dialog, **+ Add job** opens the custom-job builder (criteria, tickers, templates,
  strategies), and **Analyze…** opens the manual-search dialog. Configured custom
  jobs are listed on the overview (name + summary) with **▶ Run / Edit / Delete**;
  Edit reopens a job in the dialog. The scheduled-report card shows a live summary
  (enabled · time · days).
- **Countdown shown on the Jobs tab too.** The next-scheduled-run countdown now
  appears on both the Full list and the Jobs tab.

[0.27.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.27.0

## [0.26.0] - 2026-08-21

### Added
- **Countdown to the next scheduled run.** The Full list tab shows a live countdown
  (updating every second) to the next hosted run, computed from the stored schedule
  — e.g. "Next scheduled run in 2h 14m 03s · Fri 06:30 UTC". Shows an off state when
  the nightly run is disabled, and refreshes when you save a new schedule.
- **Index filter on the Full list.** A dropdown (All indexes / Dow 30 / Nasdaq-100 /
  S&P 500, from `/api/universe`) filters the full list to a chosen index's
  constituents, composable with the text filter and "passing only". The status line
  shows "showing N of M".

[0.26.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.26.0

## [0.25.2] - 2026-08-21

### Changed
- **History tab surfaces queued & running jobs.** The analysis-queue card is now
  "Queued & running": rows are ordered running → queued → done/error with
  color-coded status badges (running/queued highlighted), and an active count
  shows in both the card header and the tab's status line.

[0.25.2]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.25.2

## [0.25.1] - 2026-08-21

### Changed
- **Saved jobs are now shown as a list on the Jobs tab.** Each configured job
  appears as a card with its name and a summary (tickers · rule count ·
  strategies) and its own **▶ Run / Load / Delete** buttons, replacing the
  saved-jobs dropdown. Saving or deleting updates the list in place.

[0.25.1]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.25.1

## [0.25.0] - 2026-08-21

### Added
- **Persistent sort.** The results table now remembers the column you sorted by and
  the direction across reloads (in `localStorage` under `sc_sort`), instead of
  resetting to Score ▼ every time.
- **Drag-to-reorder columns.** Drag any column header to reorder the table; the
  order is saved (`sc_cols`) and restored on reload. The Ticker column stays pinned
  first. `orderedCols()` now follows the saved column order rather than a fixed one.

[0.25.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.25.0

## [0.24.0] - 2026-08-21

### Added
- **API tab.** A new 🔌 API tab on the dashboard documents every endpoint (public
  reads and key-gated writes) with method, path, and a short description —
  replacing the small API list that used to live in the footer.

### Changed
- **The nightly schedule now honours the minute.** The hosted heartbeat runs every
  5 minutes (`*/5 * * * *`) and `schedule-gate` matches the configured minute to
  that slot, so a run set for 06:15 fires at 06:15 — not the top of the hour. Five
  minutes is GitHub Actions' finest schedule resolution; the time picker now steps
  in 5-minute increments and `HEARTBEAT_MINUTES` keeps the gate and the workflow in
  sync.
- **Removed the dashboard footer.** Navigation lives in the ☰ menu, the API
  reference in the new API tab, and the disclaimer/data-sources on the About page.

[0.24.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.24.0

## [0.23.0] - 2026-08-21

### Added
- **The stored schedule now drives the hosted nightly run.** The GitHub Actions
  workflow runs on an hourly heartbeat and a new `schedule-gate` step consults the
  schedule saved from the dashboard (Jobs tab → Scheduled report, in the database)
  to decide whether *this* hour should run. So changing the time/days in the UI and
  saving actually changes when the hosted run fires — no YAML edits. New
  `stock_comber/schedule.py` (`should_run_now`) + `stock-comber schedule-gate` CLI
  command. When no schedule is stored (or no `DATABASE_URL`), it defaults to
  06:xx UTC on weekdays — the previous behaviour. Because the heartbeat is hourly,
  the run fires at the top of the configured hour (minute is approximate). A manual
  `workflow_dispatch` always runs.
- `GET /api/settings` now returns `schedule_configured` so the dashboard shows the
  true hosted default when a schedule hasn't been saved yet.

### Changed
- **Header menu is now a slide-in side drawer.** The ☰ menu opens as a panel that
  slides in from the right with a backdrop (closable via ×, the backdrop, or Esc),
  instead of a popover that fell back to a bottom sheet on narrow screens.

[0.23.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.23.0

## [0.22.0] - 2026-08-21

### Added
- **Reorganized dashboard around three tabs.** The landing view is now a **📋 Full
  list** — every company screened across all stored runs, deduped to each name's
  most recent result, with a live ticker/name filter and a "passing only" toggle.
  A **⚙️ Jobs** tab gathers the different job types in one place: the nightly
  scheduled report (enable/disable + time-of-day + days), the custom-job builder
  with saved jobs, and manual search. A **🕓 History** tab shows the analysis
  queue plus every past run and search.
- **Run a saved job in one click.** Saved custom jobs now have a **▶ Run** button
  (alongside Load / Delete) that loads the job into the builder and runs it
  immediately.
- **Nightly schedule preference.** The Jobs tab persists `schedule.enabled` and a
  derived cron (time + days) to the settings blob (key-gated). The hosted nightly
  run is still triggered by GitHub Actions; this records the preferred cadence and
  drives the optional local scheduler.
- **Navigation menu.** A ☰ menu in the header links to Settings, About, Definition
  of terms, and Strategies (plus Analytics / Backtest / Theses).
- **New reference pages** (static, no serverless functions): `about.html`,
  `glossary.html` (searchable definition of terms), and `strategies.html` (the six
  value/quality lenses + custom criteria).
- **`GET /api/runs?results=all`** returns a deduped per-company roll-up
  (`{results: [...]}`) across all stored runs, backed by a new
  `storage.list_all_results()`. No new serverless function — still 12.

### Notes
- **Where results are saved:** a deep-dive analysis (`/api/analyze`) and the
  nightly run store full per-company results (`screen_runs` + `screen_results` +
  `raw_fundamentals`); quick screens (`/api/screen`, used by custom jobs and
  multi-ticker compares) log a search summary and enqueue tickers for the ~20-min
  worker, which then stores a full run. All persistence requires a database
  (`DATABASE_URL`).

[0.22.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.22.0

## [0.21.0] - 2026-08-21

### Added
- **Saved custom jobs.** Name a custom job (its `metric op value` criteria,
  tickers, and ticked strategies) and save it to the database from the **Custom
  jobs** tab — then Load it back or Delete it. Jobs persist server-side in the
  settings blob (read publicly via `GET /api/settings`; saving is key-gated via
  `POST /api/settings`), so they survive reloads and follow you across devices.
  A new top-level `jobs` config key holds the list, validated by
  `validate_config` (each job needs a unique non-empty name and, if present,
  valid criteria/strategies). No new serverless function — stays within the
  12-function limit.

[0.21.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.21.0

## [0.20.1] - 2026-08-20

### Added
- **Activity banner.** A sticky banner at the top of the dashboard shows while a
  job is **running** (custom job / manual screen / analysis — accent, with a
  spinner) and when tickers are **queued** for the ~20-min deep-analysis worker
  (amber, auto-dismissing). Respects reduced-motion.

[0.20.1]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.20.1

## [0.20.0] - 2026-08-20

### Changed
- **Dashboard organized into tabs.** The main card now has three tabs, each
  keeping its own results and status: **📅 Scheduled report** (the latest nightly
  "hidden gems" shortlist, auto-loaded, with a Refresh button), **⚙️ Custom jobs**
  (build your own `metric op value` rules over tickers or an index template and
  run them), and **🔍 Manual searches** (the ticker search + Analyze + strategy
  picker). Templates moved into Custom jobs; manual searches no longer mix in
  custom criteria.

[0.20.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.20.0

## [0.19.2] - 2026-08-20

### Added
- **Health-score chart on Analytics.** A new "Health-score grades" chart buckets
  the composite 0–100 health of passing companies into A–F bands (one count per
  ticker, colored green/amber/red), alongside the news-sentiment chart. Backed
  by a `health` aggregation added to `/api/analytics`
  (`PostgresStorage.analytics`).

[0.19.2]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.19.2

## [0.19.1] - 2026-08-20

### Changed
- **Nightly "hidden gems" are ranked by composite health.** Every screen result
  now carries a `health_score` (the blended 0–100 Value/Quality/Growth score),
  and the nightly run sorts by it by default (`output.sort_by: "health"`, unless
  you set another sort) — so the strongest businesses rise to the top of the
  shortlist instead of ties being broken arbitrarily. `health_score` is a
  selectable/default dashboard column and is exported with each run.
  `Screener.rank` attaches it; `scoring.overall_health` is the helper.

[0.19.1]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.19.1

## [0.19.0] - 2026-08-20

### Added
- **Investment thesis tracker** (`/thesis.html`, `/api/thesis`). Write *why*
  you'd buy a stock as measurable conditions (`metric op value`, reusing the
  custom-criteria vocabulary); Stock-Comber snapshots the metrics as a
  **baseline**, then the nightly job re-checks the live fundamentals and marks
  each thesis **intact / weakening / broken**, showing exactly which conditions
  failed and how far each metric has drifted from the baseline. New
  `stock_comber/thesis.py`, a `theses` table, the `check-theses` CLI (wired into
  the scheduled screen workflow), and a "🎯 track thesis" link in the Analyze
  modal. Writes are gated by `STOCK_COMBER_API_KEY`.

[0.19.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.19.0

## [0.18.1] - 2026-08-20

### Added
- **Company snapshot header** in the Analyze deep-dive — exchange, industry,
  market cap, IPO year, shares outstanding, and a website link (with logo when
  available), from Finnhub `profile2`. Exposed as `profile` on `/api/analyze`.

[0.18.1]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.18.1

## [0.18.0] - 2026-08-20

### Added
- **Composite 0–100 scores.** The Analyze deep-dive now shows **Value**,
  **Quality**, **Growth** and a blended **Overall** score (0–100, with an A–F
  grade and a meter), computed by transparent documented bands over the
  fundamentals we already calculate — no ML, no paid data. Missing metrics are
  skipped and weights renormalised, so a score only disappears when nothing in
  that category is measurable. New `stock_comber/scoring.py`
  (`compute_scores`); exposed as `scores` on `/api/analyze`.

[0.18.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.18.0

## [0.17.0] - 2026-08-20

### Added
- **Index universe templates.** Screen the **Dow 30**, **Nasdaq-100** or
  **S&P 500** as a universe, filtered by market-cap band, volume, **sector** and
  **industry** (GICS sub-industry). Constituents ship as dated snapshots
  (`stock_comber/indices.py`).
  - **Nightly job:** set `universe.index` (+ the new `universe.nightly.industries`
    filter) in Settings; the capped, sector-diversified, rotating engine then
    draws from that index for full coverage over successive nights.
  - **Dashboard:** a **Templates** menu loads a filtered top-by-market-cap slice
    into the search box for a live side-by-side compare.
  - New read-only `GET /api/universe` returns the templates and filtered slices;
    the industry filter is honoured by `universe._passes`.

[0.17.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.17.0

## [0.16.0] - 2026-08-20

### Added
- **Store your Finnhub key from the Settings page.** A write-only key field on
  `/settings.html` saves the Finnhub API key into your database (under
  `data.finnhub_api_key`), authorized by the existing `STOCK_COMBER_API_KEY`.
  The key is **never returned** by `GET /api/settings` (redacted), a blank field
  never wipes a stored key, and the status pill reflects env **or** DB. Only the
  Finnhub key is storable — `DATABASE_URL` and `STOCK_COMBER_API_KEY` stay
  environment-only by necessity/design.

### Changed
- **Live endpoints honor DB settings.** `GET /api/screen` and `GET /api/analyze`
  now merge database-stored settings over the file defaults (via
  `effective_config`), so tuned thresholds and a stored Finnhub key drive live
  screens and deep-dives — not just the nightly job.

[0.16.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.16.0

## [0.15.4] - 2026-08-20

### Changed
- **Settings page covers all six analysts.** The Settings page (`/settings.html`)
  now lets you select and tune every strategy — the four newer lenses
  (Piotroski F-Score, Greenblatt Magic Formula, Lynch/GARP, Graham Net-Net) gain
  editable threshold cards alongside Graham and Buffett, and the custom-criteria
  metric list picks up the newer metrics (ROA, return-on-capital, earnings
  yield, NCAV/share, earnings CAGR). Saves to the database and drives the
  nightly screen, same as before. (Keys stay read-only status pills — secrets
  are set as environment variables, never entered in the browser.)

[0.15.4]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.15.4

## [0.15.3] - 2026-08-20

### Added
- **Recent searches on focus.** Focusing the (empty) ticker field now drops down
  your recent searches — deduplicated, labelled by source (🕓 analyze / live) —
  so you can re-run a prior ticker or set with one tap. Backed by the existing
  `/api/runs` search log; typing switches straight back to ticker autocomplete.

[0.15.3]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.15.3

## [0.15.2] - 2026-08-20

### Changed
- **Analyze is now a search icon inside the ticker field.** The Analyze button
  moved onto the same row as the ticker box — embedded at its right edge as a 🔍
  icon (with an "Analyze" aria-label + tooltip) — so the search row is tighter,
  especially on mobile. It shows a ⏳ while a request is in flight. Behaviour is
  unchanged: one ticker → deep-dive, several → compare table.

[0.15.2]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.15.2

## [0.15.1] - 2026-08-20

### Changed
- **Mega-cap CIK override** hardens SEC resolution for ~45 of the most-searched
  tickers (AAPL, MSFT, XOM, BRK.B, …). It is consulted only when the ticker
  map's CIK yields no annual fundamentals — the same trigger as the browse-edgar
  fallback — and is tried first, so those names resolve instantly without a
  network lookup. Because it fires only on an already-failing ticker, a wrong
  entry can never regress a ticker that currently resolves correctly.

[0.15.1]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.15.1

## [0.15.0] - 2026-08-20

### Added
- **Backtest.** A new **Backtest** page (`/backtest.html`) and `GET /api/backtest`
  replay each value lens across a company's fiscal-year history: for every year
  it re-evaluates the lens using only the fundamentals known *then* plus that
  year-end price, and compares its PASS vs. FAIL years to the **following year's**
  return — surfacing which lens had an "edge" for that name. Includes a
  per-year diverging bar chart and a ranked lens-edge table. New
  `stock_comber.backtest` and `YahooSource.fetch_history` (year-end closes).
  Point-in-time SEC fundamentals + Yahoo prices, one name at a time, no
  dividends/costs — explicitly educational, not a track record or advice.

[0.15.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.15.0

## [0.14.0] - 2026-08-20

### Added
- **Signals & alerts.** The analyst checklists now roll up into one plain
  **BUY / WATCH / AVOID** signal per company (transparent, rules-based:
  how many of the six value lenses clear it and how strongly — `stock_comber.signals`).
  Shown as a banner in the Analyze deep-dive and surfaced as an **alerts list**
  on the History page (most recently analyzed tickers, actionable first). New
  read-only `GET /api/signals` and `PostgresStorage.recent_results`. Educational
  summary — explicitly not investment advice.

[0.14.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.14.0

## [0.13.0] - 2026-08-20

### Added
- **Similar companies (same sector).** The Analyze deep-dive now lists
  same-sector peers (Finnhub `/stock/peers`): tap a peer chip to deep-dive it,
  or "Compare all in a table" to screen the whole peer group side by side.
  Exposed as `peers` on `/api/analyze` and `FinnhubSource.fetch_peers`. Needs a
  `FINNHUB_API_KEY`; degrades to a note when absent.

[0.13.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.13.0

## [0.12.1] - 2026-08-20

### Fixed
- **Mobile responsiveness.** The Strategies (and Columns/Export) menus no longer
  open off-screen on phones — on narrow viewports they become a viewport-pinned
  bottom sheet that always fits. The dashboard search row stacks and its buttons
  span full width; every page (dashboard, History, Settings, Analytics) gets
  tighter phone padding, and the Analytics charts now scale by aspect ratio
  instead of squishing. No horizontal page overflow at 360px.

[0.12.1]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.12.1

## [0.12.0] - 2026-08-20

### Changed
- **One button.** "Screen" and "Analyze now" are folded into a single **Analyze**
  button that adapts to input: **one ticker** runs the full deep-dive (all six
  analysts + news & sentiment, in the detail modal); **several tickers** compare
  them in the sortable table using the ticked strategies; an **empty box**
  reloads the latest scheduled report. The Enter key follows the same logic.

[0.12.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.12.0

## [0.11.1] - 2026-08-20

### Changed
- **Strategy picker is now a multi-select dropdown.** The Both/Graham/Buffett
  segmented buttons are replaced by a **Strategies ▾** checkbox menu listing all
  six investor lenses; tick any combination for the Screen table. Selection is
  remembered in your browser (defaults to Graham + Buffett).
- **Clearer Screen vs. Analyze now.** "Screen live" is renamed **Screen** with a
  tooltip and inline help explaining the difference: **Screen** compares up to 10
  tickers at once as a sortable table using the ticked strategies; **Analyze now**
  deep-dives a single ticker across all six analysts plus news & sentiment. Both
  are kept — they serve different jobs (batch table vs. one-ticker deep-dive).

[0.11.1]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.11.1

## [0.11.0] - 2026-08-20

### Added
- **Four more investor strategies**, all computed from the existing free SEC
  fundamentals + price and fully adjustable in config:
  - **Piotroski F-Score** (`piotroski`) — 9-signal financial-strength score.
  - **Greenblatt Magic Formula** (`greenblatt`) — earnings yield + return on capital.
  - **Peter Lynch GARP** (`lynch`) — PEG ≤ 1 with healthy growth and sane debt.
  - **Graham Net-Net / NCAV** (`netnet`) — price below net current asset value.

  Available via `--strategy`, the `strategies:` config list, and `?strategy=` on
  `/api/screen`. The dashboard **Analyze now** button now scores a ticker against
  *all six* lenses at once, each with its own pass/fail breakdown. Adds supporting
  metrics (ROA, return on capital, earnings yield, NCAV/share, earnings CAGR, PEG,
  F-score), which are also usable in custom criteria.
- **Manual analyses are logged to History.** The "Analyze now" path now records a
  `searches` entry (source `analyze`) in addition to storing the run, so every
  search — live screens and manual analyses alike — appears on the History page.

[0.11.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.11.0

## [0.10.0] - 2026-08-20

### Fixed
- **Fundamentals now resolve for tickers SEC maps to the "wrong" CIK.** SEC's
  `company_tickers.json` can point a ticker (e.g. **XOM**) at a registrant that
  has no XBRL 10-K facts, which produced an empty 0/0 screen. `fetch_company`
  now falls back to EDGAR's company search to find the CIK that actually files
  10-Ks for the ticker and re-fetches its `companyfacts`, so Graham/Buffett get
  real data. Only consulted when the mapped CIK yields nothing (no extra calls
  otherwise).

### Changed
- **Honest analysis states.** A result with no evaluable criteria no longer
  mislabels itself "near miss." The manual-analysis modal now distinguishes
  **PASS** / **did not pass** (with "met N of M criteria") from **not analyzed**,
  and, when fundamentals couldn't be retrieved, explains why instead of showing
  a blank 0/0. News sentiment still shows regardless. Added HTML-escaping for
  error text and news headlines.

[0.10.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.10.0

## [0.9.1] - 2026-08-20

### Fixed
- **Autocomplete no longer blocks "Analyze now" / "Screen live".** The ticker
  suggestions used to open as an overlay that covered the wrapped action
  buttons, so a click landed on a suggestion instead of the button and the
  analysis never ran. The suggestion list now renders in-flow beneath the
  controls (never over the buttons), closes as soon as an action starts, and
  carries proper combobox ARIA state.

[0.9.1]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.9.1

## [0.9.0] - 2026-08-20

### Added
- **Manual analysis button.** An **"Analyze now"** button on the dashboard runs
  the full, deep analysis on the first entered ticker immediately — all
  strategies, Finnhub enrichment, and recent news scored into an A–F sentiment
  grade — instead of waiting for the ~20-min queue worker. Results open in a
  modal (per-strategy pass/fail, sentiment summary, and news headlines) and,
  when a database is configured, the analysis is stored as its own run so it
  also appears in History and Analytics. Backed by a new `GET /api/analyze?ticker=…`
  endpoint (`run_analysis`, reusing `analysis.analyze_ticker`).

[0.9.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.9.0

## [0.8.0] - 2026-08-20

### Added
- **Analytics view** (`/analytics.html`) — a charts page over the stored
  history: screened-vs-passing per run (grouped bars, oldest→newest), the
  most-frequently-passing tickers, passing results by sector, and the news
  sentiment-grade distribution. Backed by a new read-only `GET /api/analytics`
  endpoint (`PostgresStorage.analytics`) that aggregates runs, results, the
  universe catalog and stored sentiment. Self-contained inline SVG, theme-aware,
  no external dependencies; linked from the dashboard and History page. Charts
  use the validated categorical palette with direct value labels.

[0.8.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.8.0

## [0.7.1] - 2026-08-20

### Added
- **On-demand analysis** — `stock-comber analyze-queue --seed AAPL,MSFT` enqueues
  and immediately analyses specific tickers; the `analyze` workflow gains a
  matching `seed` dispatch input. Handy for deep-analysing a name now instead of
  waiting for the queue.

[0.7.1]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.7.1

## [0.7.0] - 2026-08-20

### Added
- **Analysis queue.** Tickers a user screens are enqueued (`analysis_queue`
  table, `POST /api/queue`) and processed out-of-band by a new
  `analyze` GitHub Actions worker (every ~20 min) that runs a full analysis:
  all strategies, Finnhub metric enrichment, and recent **news + a sentiment
  grade**. Each processed ticker is stored as its own run. CLI:
  `stock-comber analyze-queue`. Queue status shows on the History page.
- **News & sentiment.** `FinnhubSource.fetch_news` pulls recent company news
  (free tier); `stock_comber/sentiment.py` scores headlines with a transparent
  finance lexicon into an A–F **sentiment grade** (no paid API, no ML dep),
  stored alongside the analysis.
- `GET /api/queue` (view) / `POST /api/queue` (enqueue, capped + de-duplicated).

### Notes
- Dataroma-style superinvestor ownership is a useful gem signal but has no free
  official API (scraping is fragile / against ToS); SEC 13F filings are the
  free, official alternative and a candidate for a future enrichment.

[0.7.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.7.0

## [0.6.0] - 2026-08-20

### Added
- **Activity log** — a **History page** (`public/history.html`, linked from the
  dashboard) listing stored nightly runs (date, strategies, counts, per-run
  CSV/JSON export links) and the ad-hoc **search log**. Backed by
  `GET /api/runs`. Live `/api/screen` queries are now recorded to a new
  `searches` table (query + counts) when a database is configured.
- **Ticker autocomplete** — the dashboard search box suggests tickers as you
  type (prefix/substring over the SEC ticker list), with keyboard navigation.
  Backed by `GET /api/tickers?q=` (`match_tickers` in `sec_edgar.py`).

[0.6.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.6.0

## [0.5.2] - 2026-08-20

### Fixed
- **Finnhub free-tier rate limiting (429s).** The first nightly run made ~200
  Finnhub calls and hit the ~60/min limit. Now Finnhub's budget is reserved for
  universe enrichment: it's dropped to **last** in the price chain (Yahoo/Stooq
  cover prices), per-ticker metric enrichment is **off by default**
  (`data.finnhub_enrich_results`), `fetch_profile` is a **single call** (volume
  is opt-in), calls are **throttled** (`data.finnhub_min_interval`, ~1.1s), and a
  circuit breaker stops calling Finnhub after repeated 429s in a run. A nightly
  run now uses ~1 Finnhub call per enriched name, within the free tier.

[0.5.2]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.5.2

## [0.5.1] - 2026-08-20

### Added
- **Settings page** (`public/settings.html`) — edit strategies, Graham/Buffett
  thresholds, the nightly universe filters (cap, market-cap band, volume,
  sectors, countries, extra tickers), custom criteria, and output preferences in
  the browser. Shows **key/DB status** (configured or not) without ever
  revealing secrets. Saves to the database, or **Download as YAML** when no DB is
  configured. Linked from the dashboard.
- **Settings API** (`api/settings.py`) — `GET /api/settings` returns the
  effective config + key status; `POST /api/settings?key=…` validates and merges
  changes into the stored settings (requires `DATABASE_URL` +
  `STOCK_COMBER_API_KEY`).

[0.5.1]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.5.1

## [0.5.0] - 2026-08-20

### Added
- **Nightly "hidden gems" universe** (`stock_comber/universe.py`) — instead of
  re-screening every listed company, the nightly job now screens a **capped,
  sector-diversified, rotating** pick tuned to find under-followed long-term
  value. Configurable filters: market-cap band (default $100M–$20B), minimum
  average volume, sectors, excluded sectors, countries (international included),
  per-sector cap, and nightly count (default 75).
- **Curated seed universe** (`seed_universe.py`) of ~65 diversified small/mid-cap
  and international names, expanded over time by a **Finnhub-backed catalog**
  (`universe`, `screen_state` tables): each night enriches a rotating batch with
  market cap / sector / country / volume (`FinnhubSource.fetch_profile`).
- **DB-stored settings** (`settings` table) deep-merged over the file/default
  config via `effective_config`, so a settings page can drive runs.
- `stock-comber screen --nightly` and a `universe.mode: nightly` config switch;
  the scheduled workflow now runs `--nightly` by default (with a `nightly=false`
  dispatch option for the old SEC-list mode).

### Notes
- New tickers beyond the seed come from `universe.extra_tickers` (settings) and
  the accumulating catalog; broad auto-discovery of the full symbol list is a
  planned follow-up (kept off by default to respect Finnhub's free-tier limits).

[0.5.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.5.0

## [0.4.2] - 2026-08-20

### Fixed
- **Scheduled run failed / didn't persist.** The workflow passed `--verbose`
  after the `screen` subcommand (argparse rejected it) and installed the package
  without `psycopg`, so persistence would have no-op'd even with `DATABASE_URL`
  set. The `screen` subcommand now accepts `--verbose` in either position, a
  `storage` extra provides `psycopg`, and the workflow installs `.[storage]`.

[0.4.2]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.4.2

## [0.4.1] - 2026-08-20

### Added
- **Selectable columns** in the dashboard — a Columns menu to toggle any of the
  17 metrics (plus strategy/pass/score) on or off; the choice persists in
  `localStorage`. Sorting works on whichever columns are shown.
- **Export button** — download the current results as CSV or JSON (client-side),
  with a pointer to the key-protected `/api/export` endpoint for programmatic use.

[0.4.1]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.4.1

## [0.4.0] - 2026-08-20

### Added
- **Persistence (Postgres / Neon).** New `stock_comber/storage.py` stores each
  screen run, its per-company results, and the raw retrieved fundamentals in a
  Postgres database. Activated when `DATABASE_URL` / `POSTGRES_URL` (or
  `config.storage.dsn`) is set; a no-op backend keeps the app working otherwise.
  The scheduled job persists runs when `DATABASE_URL` is configured.
- **Finnhub source** (`stock_comber/datasources/finnhub.py`), an extra source
  alongside SEC/Yahoo: added to the price chain and used to enrich each company
  with Finnhub's precomputed metrics (stored as raw data). Enabled via
  `FINNHUB_API_KEY` / `config.data.finnhub_api_key`; skipped without a key.
- **Key-protected export API** — `GET /api/export?key=…&format=csv|json[&run=<id>]`
  serves stored runs, guarded by the `STOCK_COMBER_API_KEY` env var
  (query `key` or `X-API-Key` header). Falls back to the committed report when no
  database is configured.
- `Company.extra` field for supplementary source data.

### Notes
- On a large universe, Finnhub's free-tier rate limit (~60 req/min) will throttle
  per-ticker metric calls; failures are caught and the screen continues.

[0.4.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.4.0

## [0.3.2] - 2026-08-20

### Added
- **Yahoo Finance price source** (`stock_comber/datasources/yahoo.py`), used as
  the primary price feed with Stooq as a fallback. Stooq rate-limits shared
  server IPs (e.g. Vercel), which left `price`, P/E, P/B and the Graham number
  empty; Yahoo's keyless chart endpoint is reliable from servers.
- A price-source chain in the screener (`fetch_price`) that tries each source in
  order and tolerates failures.

[0.3.2]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.3.2

## [0.3.1] - 2026-08-20

### Fixed
- **Live screen returned HTML instead of JSON in production.** Two causes:
  (1) the project had Vercel Authentication (SSO) enabled, which 302-redirected
  `/api/*` to a login page — disabled it so the public dashboard and API work;
  (2) the `builds`/`routes` config built the Python lambdas but didn't route to
  them (404). Replaced it with the standard `framework: null` +
  `outputDirectory: public` + `functions` config so `api/*.py` are served as
  regular serverless functions at `/api/*` and `public/` is the static root.

[0.3.1]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.3.1

## [0.3.0] - 2026-08-20

### Added
- **Click-through result explanations.** Clicking a row in the dashboard opens a
  detail panel: every criterion with pass/fail, actual vs. target, a plain-English
  note, the key metrics, and any data notes.
- **Data-source & context links** per company: SEC EDGAR filings, the exact
  `companyfacts` JSON used, Stooq, Yahoo Finance, Finviz, and Google Finance.
- **Custom criteria.** A new `custom` strategy evaluates user-defined
  `metric op value` rules (`stock_comber/criteria/custom.py`), configurable via
  `config.custom.criteria`, the `--strategy custom` CLI flag, the
  `/api/screen?...&custom=<json>` parameter, and an interactive builder in the
  dashboard. Validated in `validate_config`.
- Two new metrics in the bundle: `earnings_growth_5y_pct`, `revenue_growth_5y_pct`.
- `cik` is now included on every result (drives the SEC links).

[0.3.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.3.0

## [0.2.2] - 2026-08-20

### Fixed
- **Vercel build still failed** under CLI 59's zero-config Python builder, which
  demands a single entrypoint and rejects our two `/api` functions
  ("No python entrypoint found"). Switched `vercel.json` to explicit legacy
  `builds` (one `@vercel/python` lambda per `api/*.py` plus a `@vercel/static`
  build for `public/`) with `routes`, which bypasses framework auto-detection
  and restores per-file serverless functions. `includeFiles` bundles the
  `stock_comber` package into the screen function and the seed report into the
  latest function.

[0.2.2]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.2.2

## [0.2.1] - 2026-08-20

### Fixed
- **Vercel build failure** ("No python entrypoint found"). Vercel CLI 59+
  classified the repo as a single-entrypoint Python backend because of the root
  `pyproject.toml`, which conflicts with our two independent `/api` serverless
  functions. Added `.vercelignore` to hide the Python packaging files from the
  Vercel build, restoring the classic static + `/api` functions model. Local
  install and CI are unaffected (they still use `pyproject.toml`).

[0.2.1]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.2.1

## [0.2.0] - 2026-08-20

### Added
- **Deployable web app on Vercel.**
  - Static dashboard (`public/index.html`): theme-aware, responsive, sortable
    results table; loads the latest scheduled report and runs live screens.
  - Serverless API `GET /api/screen?tickers=…&strategy=…` runs a live screen for
    up to 10 tickers against SEC EDGAR + Stooq.
  - Serverless API `GET /api/latest` serves the most recent committed report.
  - `vercel.json` wiring (`public` output, Python functions with bundled
    package, root rewrite).
- Scheduled workflow now publishes `reports/latest.json` to
  `public/data/latest.json` so the deployed dashboard refreshes automatically.
- Seed `public/data/latest.json` so the dashboard renders on first deploy.

[0.2.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.2.0

## [0.1.0] - 2026-08-20

### Added
- Initial release of **Stock-Comber**, a value-investing stock screener.
- **Benjamin Graham** "defensive investor" strategy (`stock_comber/criteria/graham.py`):
  adequate size, current ratio, debt vs. working capital, earnings stability and
  growth, moderate P/E and P/B, Graham number, positive book value, optional
  dividend record.
- **Warren Buffett** quality strategy (`stock_comber/criteria/buffett.py`):
  high and consistent ROE, low leverage, strong net margin, earnings growth,
  positive free cash flow.
- Free, key-less **data sources**: SEC EDGAR (`companyfacts` fundamentals +
  ticker→CIK map) and Stooq (prices), with a TTL file cache.
- Fully **adjustable parameters** via `config/default.yaml` with deep-merge over
  built-in defaults and config validation.
- **Metrics** engine: current ratio, working capital, debt/equity, ROE, net
  margin, EPS, book value per share, free cash flow, Graham number, P/E, P/B,
  cumulative earnings growth.
- **Reports** in JSON, CSV, Markdown and HTML, plus a stable `latest.*` copy.
- **CLI** (`stock-comber`): `screen`, `config`, `validate`, `tickers`,
  `schedule`.
- **Scheduling**: GitHub Actions workflow for hosted cron runs that commit fresh
  reports, plus an optional local APScheduler runner.
- **CI** workflow running the test suite on Python 3.9 / 3.11 / 3.12.
- Test suite (27 tests) covering config, extraction, metrics, criteria, report
  rendering and the screener orchestrator.
- Claude Code project settings defaulting to Opus 4.8 with medium effort.

[0.1.0]: https://github.com/Bobs-Dev-Attic/Stock-Comber/releases/tag/v0.1.0
