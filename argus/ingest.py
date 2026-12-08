"""Ingestion engine: stream a source, normalize, idempotently upsert,
persist watermark for resume-after-kill."""
import datetime
import uuid


def _max_native(a, b):
    """Watermark: numeric max when both numeric, else lexicographic max."""
    if a is None:
        return b
    if b is None:
        return a
    if a.isdigit() and b.isdigit():
        return max(a, b, key=int)
    return max(a, b)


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
                watermark = _max_native(watermark, ev.native_id)
        except Exception as ex:
            status = f"error: {ex}"
        finished = datetime.datetime.now(datetime.timezone.utc).isoformat()
        self.store.record_run(source.name, started, finished, seen, inserted,
                              duplicate, watermark, status)
        return {"seen": seen, "inserted": inserted, "duplicate": duplicate,
                "watermark": watermark, "status": status,
                "run_id": uuid.uuid4().hex[:8]}
