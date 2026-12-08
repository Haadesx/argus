"""Persistent normalized store (SQLite). Idempotent upserts + watermarks."""
import json
import os
import sqlite3

EVENT_COLS = ["event_id", "source", "native_id", "session_id", "kind", "ts", "ts_raw",
              "role", "model", "provider", "text", "tool_name", "token_in", "token_out",
              "finish_reason", "parent_event_id", "session_parent_id",
              "quality_json", "payload_json", "schema_version"]


class Store:
    def __init__(self, path):
        parent = os.path.dirname(os.path.abspath(path))
        if parent:
            os.makedirs(parent, exist_ok=True)
        self.con = sqlite3.connect(path)
        self.con.execute("PRAGMA journal_mode=WAL")
        self._migrate()

    def _migrate(self):
        self.con.execute("""CREATE TABLE IF NOT EXISTS events (
            event_id TEXT PRIMARY KEY, source TEXT NOT NULL, native_id TEXT NOT NULL,
            session_id TEXT, kind TEXT, ts REAL, ts_raw TEXT, role TEXT, model TEXT,
            provider TEXT, text TEXT, tool_name TEXT, token_in INTEGER, token_out INTEGER,
            finish_reason TEXT, parent_event_id TEXT, session_parent_id TEXT,
            quality_json TEXT, payload_json TEXT, schema_version INTEGER)""")
        self.con.execute("CREATE INDEX IF NOT EXISTS ix_events_session ON events(session_id, ts)")
        self.con.execute("CREATE INDEX IF NOT EXISTS ix_events_source ON events(source)")
        self.con.execute("""CREATE TABLE IF NOT EXISTS ingestion_runs (
            run_id INTEGER PRIMARY KEY AUTOINCREMENT, source TEXT NOT NULL,
            started_at TEXT, finished_at TEXT, rows_seen INTEGER, inserted INTEGER,
            duplicate INTEGER, watermark TEXT, status TEXT)""")
        self.con.execute("""CREATE TABLE IF NOT EXISTS anomalies (
            id INTEGER PRIMARY KEY AUTOINCREMENT, detector TEXT, session_id TEXT,
            event_ids_json TEXT, reason TEXT, confidence REAL, created_at TEXT)""")
        self.con.commit()

    def upsert_event(self, ev):
        cur = self.con.execute(
            "INSERT OR IGNORE INTO events (%s) VALUES (%s)" %
            (", ".join(EVENT_COLS), ", ".join("?" * len(EVENT_COLS))),
            [ev.event_id, ev.source, ev.native_id, ev.session_id, ev.kind, ev.ts,
             ev.ts_raw, ev.role, ev.model, ev.provider, ev.text, ev.tool_name,
             ev.token_in, ev.token_out, ev.finish_reason, ev.parent_event_id,
             ev.session_parent_id, json.dumps(ev.quality),
             json.dumps(ev.payload) if ev.payload is not None else None,
             ev.schema_version])
        self.con.commit()
        return "inserted" if cur.rowcount == 1 else "duplicate"

    def count_events(self, source=None):
        if source:
            return self.con.execute("SELECT count(*) FROM events WHERE source=?",
                                    (source,)).fetchone()[0]
        return self.con.execute("SELECT count(*) FROM events").fetchone()[0]

    def timeline(self, session_id):
        from .model import Event
        rows = self.con.execute(
            """SELECT * FROM events WHERE session_id=?
               ORDER BY CASE WHEN ts IS NULL THEN 1 ELSE 0 END, ts ASC, rowid ASC""",
            (session_id,)).fetchall()
        cols = [d[0] for d in self.con.execute("SELECT * FROM events LIMIT 0").description]
        out = []
        for r in rows:
            d = dict(zip(cols, r))
            out.append(Event(
                event_id=d["event_id"], source=d["source"], native_id=d["native_id"],
                session_id=d["session_id"], kind=d["kind"], ts=d["ts"],
                ts_raw=d["ts_raw"], role=d["role"], model=d["model"],
                provider=d["provider"], text=d["text"], tool_name=d["tool_name"],
                token_in=d["token_in"], token_out=d["token_out"],
                finish_reason=d["finish_reason"],
                parent_event_id=d["parent_event_id"],
                session_parent_id=d["session_parent_id"],
                quality=json.loads(d["quality_json"] or "{}"),
                payload=json.loads(d["payload_json"]) if d["payload_json"] else None,
                schema_version=d["schema_version"]))
        return out

    def record_run(self, source, started_at, finished_at, seen, inserted, duplicate,
                   watermark, status):
        self.con.execute(
            """INSERT INTO ingestion_runs (source, started_at, finished_at, rows_seen,
               inserted, duplicate, watermark, status) VALUES (?,?,?,?,?,?,?,?)""",
            (source, started_at, finished_at, seen, inserted, duplicate,
             str(watermark) if watermark is not None else None, status))
        self.con.commit()

    def watermark(self, source):
        row = self.con.execute(
            """SELECT watermark FROM ingestion_runs WHERE source=? AND status='ok'
               ORDER BY run_id DESC LIMIT 1""", (source,)).fetchone()
        return row[0] if row else None
