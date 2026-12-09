"""Regression test for the report generator over a fixture store."""
import sqlite3

import argus.report as report
from argus.ingest import IngestEngine
from argus.sources.hermes_state import HermesStateMessagesSource
from argus.store import Store


def test_report_renders_real_store_contents(tmp_path):
    src_db = str(tmp_path / "src.db")
    con = sqlite3.connect(src_db)
    con.execute("CREATE TABLE messages (id INTEGER PRIMARY KEY, session_id TEXT,"
                " role TEXT, content TEXT, tool_calls TEXT, tool_name TEXT,"
                " timestamp TEXT, token_count TEXT, finish_reason TEXT)")
    con.execute("INSERT INTO messages VALUES (1,'sx','user','hello',NULL,NULL,"
                "'1000.0',NULL,'stop')")
    con.execute("INSERT INTO messages VALUES (2,'sx','assistant','hi',NULL,NULL,"
                "'1001.0',NULL,'stop')")
    con.execute("INSERT INTO messages VALUES (3,'sx','user','paste: "
                "hf_abcdefghijklmnopqrstuvwxyz0123456789 ok',NULL,NULL,"
                "'1002.0',NULL,'stop')")
    con.commit()
    con.close()

    store_path = str(tmp_path / "nested" / "a.sqlite")
    store = Store(store_path)
    IngestEngine(store).run_source(HermesStateMessagesSource(src_db))

    report.STORE = store_path
    report.OUT = str(tmp_path / "out" / "index.html")
    report.main()

    html = (tmp_path / "out" / "index.html").read_text()
    assert '"events": 3' in html          # real count, not hardcoded
    assert "sx" in html                   # real session id in timeline data
    assert "REAL DATA" in html            # provenance label present
    # secret redaction: the pasted HF token must not reach the interface
    assert "hf_abcdefghijklmnopqrstuvwxyz0123456789" not in html
    assert "[hf_token]" in html
