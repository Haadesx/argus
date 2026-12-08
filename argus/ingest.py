"""Ingestion engine: stream a source, normalize, idempotently upsert,
persist watermark for resume-after-kill."""
import datetime
import uuid

from .store import EVENT_COLS  # noqa: F401 (schema reference)


class IngestEngine:
    def __init__(self, store):
        self.store = store

    def run_source(self, source, limit=None, after_id=None):
        started = datetime.datetime.now(datetime.timezone.utc).isoformat()
        seen = inserted = duplicate = 0
        watermark = None
        status = "ok"
        try:
            for row in source.iter_raw(limit=limit, after_id=after_id):
                seen += 1
                ev = source.normalize(row)
                res = self.store.upsert_event(ev)
                inserted += res == "inserted"
                duplicate += res == "duplicate"
                nid = ev.native_id
                if watermark is None or (nid.isdigit() and (watermark.isdigit()
                                                           and int(nid) > int(watermark)
                                                           or not watermark.isdigit())):
                    watermark = nid
        except Exception as ex:
            status = f"error: {ex}"
        finished = datetime.datetime.now(datetime.timezone.utc).isoformat()
        self.store.record_run(source.name, started, finished, seen, inserted,
                              duplicate, watermark, status)
        return {"seen": seen, "inserted": inserted, "duplicate": duplicate,
                "watermark": watermark, "status": status,
                "run_id": uuid.uuid4().hex[:8]}
