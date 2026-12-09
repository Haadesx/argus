"""ARGUS report generator: query the ingested store, emit a self-contained HTML
dashboard over REAL data (no synthetic examples unless labeled)."""
import json
import os
import sqlite3
import sys

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORE = os.path.join(WS, "data", "argus.sqlite")
OUT = os.path.join(WS, "site", "index.html")


def main():
    con = sqlite3.connect(f"file:{STORE}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row

    totals = dict(con.execute(
        "SELECT count(*) AS events, count(DISTINCT session_id) AS sessions,"
        " min(ts) AS first_ts, max(ts) AS last_ts FROM events").fetchone())
    by_kind = [dict(r) for r in con.execute(
        "SELECT kind, count(*) AS n FROM events GROUP BY kind ORDER BY n DESC")]
    by_role = [dict(r) for r in con.execute(
        "SELECT role, count(*) AS n FROM events GROUP BY role ORDER BY n DESC")]
    top_sessions = [dict(r) for r in con.execute(
        "SELECT session_id, count(*) AS n, min(ts) AS first_ts, max(ts) AS last_ts"
        " FROM events WHERE session_id IS NOT NULL GROUP BY session_id"
        " ORDER BY n DESC LIMIT 50")]
    runs = [dict(r) for r in con.execute(
        "SELECT source, started_at, finished_at, rows_seen, inserted, duplicate,"
        " watermark, status FROM ingestion_runs ORDER BY run_id DESC LIMIT 10")]
    flags = {}
    for (qj,) in con.execute("SELECT quality_json FROM events"):
        for k, v in json.loads(qj or "{}").items():
            flags[f"{k}={v}"] = flags.get(f"{k}={v}", 0) + 1
    timelines = {}
    for r in top_sessions[:12]:
        sid = r["session_id"]
        timelines[sid] = [
            {"ts": e["ts"], "kind": e["kind"], "role": e["role"],
             "tool": e["tool_name"], "text": (e["text"] or "")[:400],
             "finish": e["finish_reason"], "quality": e["quality_json"]}
            for e in con.execute(
                "SELECT ts, kind, role, tool_name, text, finish_reason, quality_json"
                " FROM events WHERE session_id=? ORDER BY"
                " CASE WHEN ts IS NULL THEN 1 ELSE 0 END, ts ASC", (sid,))]

    data = {"totals": totals, "by_kind": by_kind, "by_role": by_role,
            "top_sessions": top_sessions, "runs": runs, "flags": flags,
            "timelines": timelines,
            "label": "REAL DATA: live Hermes state.db messages, first 20,000 rows"
                     " ingested 2026-12-08. No synthetic examples on this page."}
    html = TEMPLATE.replace("__DATA__", json.dumps(data))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        f.write(html)
    print(f"wrote {OUT} ({os.path.getsize(OUT)} bytes)")
    print(f"events={totals['events']} sessions={totals['sessions']} "
          f"timelines={len(timelines)}")


TEMPLATE = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>ARGUS — execution intelligence</title>
<style>
body{font:14px/1.45 ui-monospace,Menlo,monospace;background:#111;color:#ddd;margin:0;padding:24px}
h1{font-size:18px;margin:0 0 4px} h2{font-size:14px;margin:22px 0 8px;color:#9ad}
.sub{color:#888;margin-bottom:18px;font-size:12px}
.cards{display:flex;gap:12px;flex-wrap:wrap}
.card{background:#1b1b1b;border:1px solid #333;border-radius:8px;padding:10px 14px;min-width:150px}
.card b{display:block;font-size:20px;color:#fff} .card span{font-size:11px;color:#999}
table{border-collapse:collapse;width:100%;font-size:12px}
td,th{border-bottom:1px solid #2a2a2a;padding:4px 8px;text-align:left}
th{color:#999}
select{background:#1b1b1b;color:#ddd;border:1px solid #444;padding:4px;border-radius:4px}
.ev{border-left:3px solid #555;margin:2px 0;padding:3px 8px;background:#181818;font-size:12px}
.ev.tool_call{border-color:#d80} .ev.message{border-color:#386}
.ev .t{color:#777} .ev .k{color:#d80} .ev .r{color:#6cf}
.flag{display:inline-block;background:#222;border:1px solid #3a3a3a;border-radius:4px;
padding:1px 6px;margin:2px;font-size:11px;color:#bbb}
.note{background:#1d2a1d;border:1px solid #2c4a2c;border-radius:6px;padding:8px 12px;
font-size:12px;color:#9c9;margin:14px 0}
</style></head><body>
<h1>ARGUS — autonomous agent execution intelligence</h1>
<div class="sub" id="sub"></div>
<div class="note" id="label"></div>
<h2>Ecosystem overview</h2><div class="cards" id="cards"></div>
<h2>Event kinds / roles</h2><div class="cards" id="kinds"></div>
<h2>Execution timeline</h2>
<select id="sess"></select><div id="tl" style="margin-top:10px"></div>
<h2>Uncertainty / quality flags (all ingested events)</h2><div id="flags"></div>
<h2>Ingestion runs (idempotency evidence)</h2><table id="runs"></table>
<script>
const D = __DATA__;
const fmt = t => t == null ? "unknown" : new Date(t*1000).toISOString().slice(0,19).replace("T"," ");
document.getElementById("sub").textContent =
  `store: data/argus.sqlite | first event ${fmt(D.totals.first_ts)} | last ${fmt(D.totals.last_ts)}`;
document.getElementById("label").textContent = D.label;
const card = (v,l) => `<div class="card"><b>${v}</b><span>${l}</span></div>`;
document.getElementById("cards").innerHTML =
  card(D.totals.events,"events ingested")+card(D.totals.sessions,"sessions")+
  card(D.by_kind.length,"event kinds")+card(D.runs.length,"ingestion runs recorded");
document.getElementById("kinds").innerHTML =
  D.by_kind.map(k=>card(k.n,k.kind)).join("")+
  D.by_role.map(k=>card(k.n,"role: "+k.role)).join("");
const sel = document.getElementById("sess");
D.top_sessions.forEach((s,i)=>{
  const o=document.createElement("option"); o.value=s.session_id;
  o.textContent=`${s.session_id.slice(0,16)}… (${s.n} events)`; sel.appendChild(o);});
function drawTL(sid){
  const evs = D.timelines[sid]||[];
  document.getElementById("tl").innerHTML = evs.map(e=>
    `<div class="ev ${e.kind}"><span class="t">${fmt(e.ts)}</span> `+
    `<span class="k">${e.kind}</span> <span class="r">${e.role||""}</span> `+
    (e.tool?` tool=${e.tool} `:"")+
    `${(e.text||"").replace(/</g,"&lt;").slice(0,180)}`+
    (e.finish?` <span class="t">[${e.finish}]</span>`:"")+`</div>`).join("");
}
sel.onchange = ()=>drawTL(sel.value);
if (D.top_sessions.length){ sel.value = D.top_sessions[0].session_id; drawTL(sel.value); }
document.getElementById("flags").innerHTML =
  Object.entries(D.flags).sort((a,b)=>b[1]-a[1])
  .map(([k,n])=>`<span class="flag">${k} × ${n}</span>`).join("");
document.getElementById("runs").innerHTML =
  "<tr><th>source</th><th>started</th><th>seen</th><th>inserted</th><th>dup</th><th>watermark</th><th>status</th></tr>"+
  D.runs.map(r=>`<tr><td>${r.source}</td><td>${r.started_at.slice(0,19)}</td><td>${r.rows_seen}</td>`+
    `<td>${r.inserted}</td><td>${r.duplicate}</td><td>${r.watermark}</td><td>${r.status}</td></tr>`).join("");
</script></body></html>
"""

if __name__ == "__main__":
    main()
