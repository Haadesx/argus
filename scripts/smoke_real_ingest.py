"""Real-data smoke: stream live Hermes state.db messages into the ARGUS store.
Read-only on ~/.hermes. Measures throughput, RSS, reconciliation, idempotency."""
import os
import resource
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from argus.store import Store
from argus.ingest import IngestEngine
from argus.sources.hermes_state import HermesStateMessagesSource

HERMES = os.path.expanduser("~/.hermes")
HERE = os.path.dirname(os.path.abspath(__file__))
LIMIT = int(os.environ.get("ARGUS_SMOKE_LIMIT", "20000"))


def main():
    store = Store(os.path.join(HERE, "..", "data", "argus.sqlite"))
    eng = IngestEngine(store)
    src = HermesStateMessagesSource(os.path.join(HERMES, "state.db"))

    t0 = time.time()
    r1 = eng.run_source(src, limit=LIMIT)
    dt = time.time() - t0
    rss_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024 * 1024)

    t0 = time.time()
    r2 = eng.run_source(src, limit=LIMIT)
    dt2 = time.time() - t0

    tl = store.timeline(store.con.execute(
        "SELECT session_id FROM events WHERE session_id IS NOT NULL "
        "GROUP BY session_id ORDER BY count(*) DESC LIMIT 1").fetchone()[0])

    print(f"run1: {r1}  wall={dt:.2f}s  rate={r1['inserted']/max(dt,1e-9):.0f} ev/s  "
          f"peak_rss={rss_mb:.0f}MB")
    print(f"run2 (idempotency): {r2}  wall={dt2:.2f}s")
    print(f"store total events: {store.count_events()}")
    print(f"busiest session timeline: {len(tl)} events; first={tl[0].kind}@{tl[0].ts} "
          f"last={tl[-1].kind}@{tl[-1].ts}")
    q = store.con.execute(
        "SELECT quality_json FROM events LIMIT 20000").fetchall()
    import json as _j
    flags = {}
    for (qj,) in q:
        for k, v in (_j.loads(qj or "{}")).items():
            flags[f"{k}={v}"] = flags.get(f"{k}={v}", 0) + 1
    print("quality flag distribution (sample<=20k):", flags)


if __name__ == "__main__":
    main()
