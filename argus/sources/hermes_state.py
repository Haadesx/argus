"""Adapter: Hermes state.db `messages` table -> canonical Events.

Read-only source. Streaming rowid cursor. Malformed/missing fields are
preserved with explicit quality flags (contract A3)."""
import json
import sqlite3

from ..model import Event

COLS = ["id", "session_id", "role", "content", "tool_calls", "tool_name",
        "timestamp", "token_count", "finish_reason"]


class HermesStateMessagesSource:
    name = "hermes_state_messages"

    def __init__(self, db_path):
        self.db_path = db_path

    def iter_raw(self, limit=None, after_id=None):
        con = sqlite3.connect(f"file:{self.db_path}?mode=ro", uri=True)
        con.row_factory = sqlite3.Row
        q = "SELECT %s FROM messages WHERE id > ? ORDER BY id" % ", ".join(COLS)
        cur = con.execute(q, (after_id or 0,))
        n = 0
        for row in cur:
            yield dict(row)
            n += 1
            if limit and n >= limit:
                break
        con.close()

    def normalize(self, row):
        q = {}
        native_id = str(row["id"])
        ts_raw = row["timestamp"]
        ts = None
        if ts_raw is not None:
            try:
                ts = float(ts_raw)
                q["timestamp_parsed"] = True
            except (TypeError, ValueError):
                q["timestamp_parsed"] = False
        q["timestamp_raw_preserved"] = ts_raw is not None

        kind = "message"
        payload = None
        tool_name = row["tool_name"]
        tc_raw = row["tool_calls"]
        if tc_raw:
            try:
                parsed = json.loads(tc_raw)
                if isinstance(parsed, list) and parsed:
                    kind = "tool_call"
                    q["tool_calls_parsed"] = True
                    payload = {"tool_calls": parsed}
                    fn = parsed[0].get("function") if isinstance(parsed[0], dict) else None
                    if isinstance(fn, dict) and fn.get("name"):
                        tool_name = fn["name"]
                else:
                    payload = {"tool_calls": parsed}
                    q["tool_calls_parsed"] = True
            except (ValueError, TypeError):
                q["tool_calls_parse_error"] = True
                payload = None

        token_count = row["token_count"]
        token_in = token_out = None
        if token_count is not None:
            try:
                tc = int(token_count)
                if row["role"] == "assistant":
                    token_out = tc
                elif row["role"] == "user":
                    token_in = tc
                q["token_role_inferred"] = True
            except (TypeError, ValueError):
                q["token_count_parse_error"] = True

        return Event(
            event_id=Event.make_id(self.name, native_id),
            source=self.name, native_id=native_id,
            session_id=row["session_id"], kind=kind,
            ts=ts, ts_raw=None if ts_raw is None else str(ts_raw),
            role=row["role"], model=None, provider=None,
            text=row["content"], tool_name=tool_name,
            token_in=token_in, token_out=token_out,
            finish_reason=row["finish_reason"],
            parent_event_id=None, session_parent_id=None,
            quality=q, payload=payload)
