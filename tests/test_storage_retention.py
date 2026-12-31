"""Retention, compaction and full-database behaviour of the Postgres backend.

The SQL tests need a scratch Postgres: set TEST_DATABASE_URL (CI does). Each one
runs in its own throwaway schema, so nothing else in that database is touched.
"""

import os
import uuid

import pytest

from stock_comber import cli, storage
from stock_comber.config import load_config, validate_config
from stock_comber.models import Company, Quote, ScreenResult
from stock_comber.storage import (
    DEFAULT_RETENTION, NullStorage, PostgresStorage, retention_policy,
)

DSN = os.environ.get("TEST_DATABASE_URL")
needs_pg = pytest.mark.skipif(not DSN, reason="TEST_DATABASE_URL not set")


class DiskFull(Exception):
    sqlstate = "53100"


# -- no database needed ----------------------------------------------------

def test_config_defaults_match_storage_defaults():
    cfg = load_config()
    assert cfg["storage"]["retention"] == DEFAULT_RETENTION
    assert cfg["storage"]["auto_prune"] is False
    assert retention_policy({"storage": {"retention": {"runs_days": 7}}}) == {
        **DEFAULT_RETENTION, "runs_days": 7}


@pytest.mark.parametrize("bad", [0, -1, 1.5, "30", True, None])
def test_retention_rejects_unsafe_windows(bad):
    cfg = load_config()
    cfg["storage"]["retention"]["runs_days"] = bad
    assert any("runs_days" in p for p in validate_config(cfg))


class _Conn:
    def __init__(self, exc):
        self.exc, self.rolled_back = exc, False

    def cursor(self):
        return self

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def execute(self, *a):
        raise self.exc

    def rollback(self):
        self.rolled_back = True


def test_full_database_does_not_break_schema_check():
    store, conn = PostgresStorage("postgresql://x/full"), _Conn(DiskFull())
    store._ensure_schema(conn)                 # must not raise: reads still work
    assert conn.rolled_back
    assert not store._schema_ready             # retried once there is room


def test_other_schema_errors_still_raise():
    with pytest.raises(ValueError):
        PostgresStorage("postgresql://x/other")._ensure_schema(_Conn(ValueError()))


def test_schema_is_ensured_once_per_process(monkeypatch):
    monkeypatch.setattr(storage, "_SCHEMA_READY", {"postgresql://x/ready"})
    # A fresh object (get_storage() makes one per call) must not re-run the DDL.
    PostgresStorage("postgresql://x/ready")._ensure_schema(_Conn(AssertionError()))


class _PruneStore(NullStorage):
    enabled = True

    def __init__(self):
        self.calls = []

    def get_settings(self):   # an anonymous /api/settings write
        return {"storage": {"auto_prune": True, "retention": {"runs_days": 1}}}

    def prune(self, policy=None, dry_run=True):
        self.calls.append((policy, dry_run))
        return {"screen_runs": 0}


def test_prune_is_dry_run_by_default_and_ignores_db_settings(monkeypatch, capsys):
    store = _PruneStore()
    monkeypatch.setattr(storage, "get_storage", lambda *a, **k: store)
    assert cli.main(["storage-prune"]) == 0
    assert store.calls == [(DEFAULT_RETENTION, True)]
    assert "Dry run" in capsys.readouterr().out
    assert cli.main(["storage-prune", "--yes"]) == 0
    assert store.calls[-1] == (DEFAULT_RETENTION, False)
    # Destructive extras need the explicit confirmation.
    assert cli.main(["storage-prune", "--compact"]) == 2
    assert cli.main(["storage-prune", "--reset-raw"]) == 2
    # Nor can a DB setting switch auto-prune on.
    n = len(store.calls)
    assert cli.main(["run-jobs"]) == 0
    assert len(store.calls) == n


def test_schedule_gate_never_fires_while_hosted_scheduling_is_off(monkeypatch, tmp_path):
    out = tmp_path / "out"
    monkeypatch.setenv("GITHUB_OUTPUT", str(out))
    monkeypatch.setattr(storage, "get_storage", lambda *a, **k: NullStorage())
    assert cli.main(["schedule-gate"]) == 0
    assert out.read_text() == "run=false\n"


# -- against a real Postgres -----------------------------------------------

@pytest.fixture
def store():
    import psycopg
    schema = "t_" + uuid.uuid4().hex[:12]
    with psycopg.connect(DSN, autocommit=True) as c:
        c.execute(f"CREATE SCHEMA {schema}")
    sep = "&" if "?" in DSN else "?"
    yield PostgresStorage(f"{DSN}{sep}options=-csearch_path%3D{schema}")
    with psycopg.connect(DSN, autocommit=True) as c:
        c.execute(f"DROP SCHEMA {schema} CASCADE")


def _save(store, ticker, days_ago=0, strategy="graham", extra=None):
    company = Company(ticker=ticker, quote=Quote(ticker=ticker, price=1.0))
    company.extra = extra
    res = ScreenResult(ticker=ticker, name=ticker, strategy=strategy, passed=True,
                       score=1, max_score=1)
    run_id = store.save_run([res], {ticker: company}, meta={"source": "schedule"})
    with store._connect() as c:
        c.execute("UPDATE screen_runs SET created_at = now() - make_interval(days => %s) "
                  "WHERE id = %s", (days_ago, run_id))
    return run_id


def _col(store, sql):
    with store._connect() as c:
        return [r[0] for r in c.execute(sql).fetchall()]


@needs_pg
def test_save_run_keeps_one_raw_snapshot_per_ticker(store):
    _save(store, "AAA", extra={"sentiment": {"grade": "A"}})
    _save(store, "BBB")
    for _ in range(3):
        _save(store, "AAA")
    rows = _col(store, "SELECT count(*) FROM raw_fundamentals WHERE ticker = 'AAA'")
    assert rows == [2]     # latest plain snapshot + last one carrying sentiment
    assert store.analytics()["sentiment"] == [{"grade": "A", "count": 1}]
    _save(store, "AAA", extra={"sentiment": {"grade": "B"}})
    assert _col(store, "SELECT finnhub->'sentiment'->>'grade' FROM raw_fundamentals "
                       "WHERE ticker = 'AAA'") == ["B"]
    assert _col(store, "SELECT count(*) FROM raw_fundamentals WHERE ticker='BBB'") == [1]


@needs_pg
def test_prune_keeps_latest_result_and_recent_runs(store):
    gone = _save(store, "AAA", 90)
    kept_latest = _save(store, "AAA", 60)          # old, but AAA's newest result
    kept_strategy = _save(store, "AAA", 80, "buffett")
    superseded = _save(store, "BBB", 50)
    recent = _save(store, "BBB", 2)
    before = {(r["ticker"], r["strategy"], r["run_id"]) for r in store.list_all_results()}
    policy = {**DEFAULT_RETENTION, "min_runs": 1}

    dry = store.prune(policy)                       # dry run changes nothing
    assert set(_col(store, "SELECT id FROM screen_runs")) == {
        gone, kept_latest, kept_strategy, superseded, recent}
    assert store.prune(policy, dry_run=False) == dry
    assert dry["screen_results"] == 2 and dry["screen_runs"] == 2

    assert set(_col(store, "SELECT id FROM screen_runs")) == {
        kept_latest, kept_strategy, recent}
    after = {(r["ticker"], r["strategy"], r["run_id"]) for r in store.list_all_results()}
    assert after == before                          # the Full list is unchanged
    assert sum(store.prune(policy, dry_run=False).values()) == 0   # idempotent


@needs_pg
def test_prune_min_runs_protects_a_quiet_database(store):
    for d in (100, 90, 80):
        _save(store, "AAA", d)
    store.prune(DEFAULT_RETENTION, dry_run=False)
    assert len(store.list_runs()) == 3


@needs_pg
def test_prune_logs_and_queue_but_not_user_data(store):
    store.save_settings({"strategies": ["graham"]})
    store.create_thesis("AAA", "why", [], {})
    store.upsert_universe([{"ticker": "AAA", "sector": "Tech"}])
    for _ in range(2):
        store.record_api_call("screen", "GET", 200, "ip", "ip:x")
        store.log_search("live", ["AAA"], [], None, 1, 0)
    store.enqueue(["DONE", "WAIT"])
    store.mark_queue("DONE", "done")
    with store._connect() as c:
        c.execute("UPDATE api_audit SET ts = now() - interval '1 year' WHERE id = 1")
        c.execute("UPDATE searches SET created_at = now() - interval '1 year' WHERE id = 1")
        c.execute("UPDATE analysis_queue SET updated_at = now() - interval '1 year'")
    out = store.prune(dry_run=False)
    assert (out["api_audit"], out["searches"], out["analysis_queue"]) == (1, 1, 1)
    assert [q["ticker"] for q in store.list_queue()] == ["WAIT"]
    assert len(store.list_theses()) == 1 and len(store.get_universe()) == 1
    assert _col(store, "SELECT data FROM settings") == [{"strategies": ["graham"]}]


@needs_pg
def test_compact_report_and_reset_raw(store):
    _save(store, "AAA", extra={"sentiment": {"grade": "A"}, "pad": os.urandom(200_000).hex()})
    sizes = {t["table"]: t for t in store.storage_report()["tables"]}
    assert sizes["raw_fundamentals"]["rows"] == 1
    with store._connect() as c:
        c.execute("DELETE FROM raw_fundamentals")
    out = {c["table"]: c for c in store.compact()}
    assert out["raw_fundamentals"]["mode"] == "full"
    assert out["raw_fundamentals"]["after"] < out["raw_fundamentals"]["before"]
    store.reset_raw()
    _save(store, "BBB")                             # table exists and accepts writes
    assert _col(store, "SELECT ticker FROM raw_fundamentals") == ["BBB"]
    assert {r["ticker"] for r in store.list_all_results()} == {"AAA", "BBB"}
