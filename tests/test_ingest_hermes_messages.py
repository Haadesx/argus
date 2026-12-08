"""TDD cycle 1: Hermes state.db messages -> canonical Event ingestion.

Fixture mirrors the REAL state.db messages columns (measured 2026-12-08):
id, session_id, role, content, tool_calls, tool_name, timestamp,
token_count, finish_reason.
"""
import json
import os
import sqlite3

import pytest

from argus.model import Event
from argus.store import Store
from argus.ingest import IngestEngine
from argus.sources.hermes_state import HermesStateMessagesSource

COLS = ["id", "session_id", "role", "content", "tool_calls", "tool_name",
        "timestamp", "token_count", "finish_reason"]


def make_source_db(path, rows):
    con = sqlite3.connect(path)
    con.execute("CREATE TABLE messages (%s)" %
                ", ".join(c + (" INTEGER PRIMARY KEY" if c == "id" else " TEXT")
                          for c in COLS))
    for r in rows:
        con.execute("INSERT INTO messages (%s) VALUES (%s)" %
                    (", ".join(COLS), ", ".join("?" * len(COLS))), r)
    con.commit()
    con.close()


BASE_ROWS = [
    # id, session, role, content, tool_calls, tool_name, ts, token_count, finish
    (1, "s1", "assistant", "calling tool",
     json.dumps([{"id": "c1", "function": {"name": "terminal", "arguments": "{}"}}]),
     None, "1000.5", None, "tool_calls"),
    (2, "s1", "assistant", "malformed",
     "{oops not json", None, "2000.0", None, "stop"),
    (3, "s1", "user", "bad timestamp row",
     None, None, "not-a-number", 42, "stop"),
    (4, "s2", "assistant", "plain",
     None, None, "500.0", 77, "stop"),
]


@pytest.fixture
def src(tmp_path):
    db = str(tmp_path / "src.db")
    make_source_db(db, BASE_ROWS)
    return HermesStateMessagesSource(db)


@pytest.fixture
def store(tmp_path):
    return Store(str(tmp_path / "argus.sqlite"))


def test_normalize_tool_call_message(src):
    ev = src.normalize(dict(zip(COLS, BASE_ROWS[0])))
    assert ev.kind == "tool_call"
    assert ev.tool_name == "terminal"
    assert ev.session_id == "s1"
    assert ev.ts == 1000.5
    assert ev.ts_raw == "1000.5"
    assert ev.quality.get("timestamp_parsed") is True
    assert ev.quality.get("tool_calls_parsed") is True
    assert ev.event_id == Event.make_id("hermes_state_messages", "1")


def test_normalize_malformed_tool_calls_keeps_event_with_flag(src):
    ev = src.normalize(dict(zip(COLS, BASE_ROWS[1])))
    assert ev.kind == "message"          # not dropped
    assert ev.payload is None
    assert ev.quality.get("tool_calls_parse_error") is True
    assert ev.text == "malformed"


def test_bad_timestamp_is_explicit_unknown(src):
    ev = src.normalize(dict(zip(COLS, BASE_ROWS[2])))
    assert ev.ts is None
    assert ev.ts_raw == "not-a-number"
    assert ev.quality.get("timestamp_parsed") is False


def test_token_role_inference_is_flagged(src):
    ev = src.normalize(dict(zip(COLS, BASE_ROWS[3])))
    assert ev.token_out == 77            # assistant -> output side
    assert ev.quality.get("token_role_inferred") is True


def test_idempotent_double_ingest(store, src):
    eng = IngestEngine(store)
    r1 = eng.run_source(src)
    r2 = eng.run_source(src)
    assert r1["inserted"] == 4
    assert r2["inserted"] == 0
    assert r2["duplicate"] == 4
    assert store.count_events() == 4


def test_timeline_orders_out_of_order_inserts(store, src):
    eng = IngestEngine(store)
    eng.run_source(src)
    tl = store.timeline("s1")
    assert [e.ts for e in tl] == [1000.5, 2000.0, None]  # unknowns last, stable


def test_watermark_persisted_for_resume(store, src):
    eng = IngestEngine(store)
    eng.run_source(src)
    assert store.watermark(src.name) == "4"
