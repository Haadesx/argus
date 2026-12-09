"""ARGUS report generator: query the ingested store, emit a self-contained HTML
dashboard over REAL data (no synthetic examples unless labeled).

Output lives in docs/index.html so GitHub Pages can serve it.
"""
import json
import os
import re
import sqlite3

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORE = os.path.join(WS, "data", "argus.sqlite")
OUT = os.path.join(WS, "docs", "index.html")

# Secret patterns that must never reach the interface (mission §15):
# conversation excerpts may contain pasted credentials.
REDACT = [
    (re.compile(r"hf_[A-Za-z0-9]{20,}"), "[hf_token]"),
    (re.compile(r"sk-[A-Za-z0-9_\-]{20,}"), "[openai_key]"),
    (re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"), "[gh_token]"),
    (re.compile(r"(Bearer\s+)[A-Za-z0-9._\-]{16,}"), r"\1[bearer]"),
]


def redact(s):
    for rx, repl in REDACT:
        s = rx.sub(repl, s)
    return s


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
             "tool": e["tool_name"], "text": redact((e["text"] or "")[:400]),
             "finish": e["finish_reason"], "quality": e["quality_json"]}
            for e in con.execute(
                "SELECT ts, kind, role, tool_name, text, finish_reason, quality_json"
                " FROM events WHERE session_id=? ORDER BY"
                " CASE WHEN ts IS NULL THEN 1 ELSE 0 END, ts ASC", (sid,))]

    data = {"totals": totals, "by_kind": by_kind, "by_role": by_role,
            "top_sessions": top_sessions, "runs": runs, "flags": flags,
            "timelines": timelines,
            "label": "REAL DATA — live Hermes state.db messages, first 20,000 rows,"
                     " ingested 2026-12-08. No synthetic examples on this page."}
    html = TEMPLATE.replace("__DATA__", json.dumps(data))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        f.write(html)
    print(f"wrote {OUT} ({os.path.getsize(OUT)} bytes)")
    print(f"events={totals['events']} sessions={totals['sessions']} "
          f"timelines={len(timelines)}")


TEMPLATE = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ARGUS — execution intelligence</title>
<style>
:root{--bg:#0b0e14;--panel:#131722;--panel2:#171c28;--line:#232a39;--ink:#e6ebf4;
--dim:#8b96ab;--accent:#4cc9f0;--accent2:#b388ff;--ok:#3ddc97;--warn:#ffb454;--bad:#ff6b6b}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
font:14px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
code,.mono{font-family:ui-monospace,SFMono-Regular,Menlo,monospace}
header{padding:28px 32px 20px;border-bottom:1px solid var(--line);
background:linear-gradient(180deg,#101625 0%,var(--bg) 100%)}
header h1{margin:0;font-size:24px;letter-spacing:.5px}
header h1 b{color:var(--accent)}
header .tag{color:var(--dim);font-size:13px;margin-top:4px}
.wrap{max-width:1180px;margin:0 auto;padding:0 32px}
.note{margin:18px 0;padding:10px 14px;border:1px solid #1d3a2a;border-left:3px solid var(--ok);
border-radius:6px;background:#0f1a14;color:#9fe0bd;font-size:13px}
h2{font-size:13px;letter-spacing:1.4px;text-transform:uppercase;color:var(--accent2);
margin:30px 0 12px;display:flex;align-items:center;gap:10px}
h2::after{content:"";flex:1;height:1px;background:var(--line)}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:12px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px 16px;
position:relative;overflow:hidden}
.card::before{content:"";position:absolute;left:0;top:0;bottom:0;width:3px;background:var(--accent)}
.card b{display:block;font-size:26px;font-weight:650;color:#fff;line-height:1.15}
.card span{font-size:11px;color:var(--dim);letter-spacing:.4px;text-transform:uppercase}
.card.alt::before{background:var(--accent2)}
table{border-collapse:collapse;width:100%;font-size:12.5px;background:var(--panel);
border:1px solid var(--line);border-radius:10px;overflow:hidden}
th{background:var(--panel2);color:var(--dim);text-align:left;font-weight:600;
letter-spacing:.4px;padding:8px 12px;font-size:11px;text-transform:uppercase}
td{border-top:1px solid var(--line);padding:7px 12px}
select{background:var(--panel2);color:var(--ink);border:1px solid var(--line);
border-radius:8px;padding:7px 10px;font-size:13px;min-width:320px}
.ev{display:grid;grid-template-columns:150px 100px 80px 1fr;gap:10px;align-items:baseline;
background:var(--panel);border:1px solid var(--line);border-radius:8px;
padding:7px 12px;margin:5px 0;font-size:12.5px}
.ev .t{color:var(--dim);font-family:ui-monospace,Menlo,monospace;font-size:11px}
.chip{display:inline-block;padding:1px 8px;border-radius:999px;font-size:10.5px;
letter-spacing:.4px;border:1px solid}
.chip.kind-tool_call{color:var(--warn);border-color:#4a3417;background:#241a0c}
.chip.kind-message{color:var(--accent);border-color:#173a4a;background:#0c1a24}
.chip.role-user{color:var(--accent2);border-color:#33254a;background:#160f24}
.chip.role-assistant{color:var(--ok);border-color:#1d3a2a;background:#0f1a14}
.chip.role-system{color:var(--dim);border-color:var(--line);background:var(--panel2)}
.ev .x{color:#c6cfdc;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pill{padding:1px 9px;border-radius:999px;font-size:11px;border:1px solid}
.pill.ok{color:var(--ok);border-color:#1d3a2a;background:#0f1a14}
.pill.err{color:var(--bad);border-color:#4a1d1d;background:#240c0c}
.flag{display:inline-block;background:var(--panel2);border:1px solid var(--line);
border-radius:6px;padding:2px 8px;margin:3px;font-size:11.5px;color:#aab4c6}
footer{margin:40px 0 24px;color:var(--dim);font-size:12px;border-top:1px solid var(--line);
padding-top:14px}
@media(max-width:760px){.ev{grid-template-columns:110px 1fr}.ev .x{grid-column:1/-1}}
</style></head><body>
<header><div class="wrap">
<h1><b>ARGUS</b> — autonomous agent execution intelligence</h1>
<div class="tag">observability · forensics · failure intelligence · evaluation — Hermes ecosystem</div>
</div></header>
<div class="wrap">
<div class="note" id="label"></div>
<h2>Ecosystem overview</h2><div class="cards" id="cards"></div>
<h2>Event distribution</h2><div class="cards" id="kinds"></div>
<h2>Execution timeline</h2>
<div style="margin:6px 0 12px"><select id="sess"></select></div>
<div id="tl"></div>
<h2>Uncertainty &amp; quality flags</h2><div id="flags"></div>
<h2>Ingestion runs — idempotency evidence</h2><table id="runs"></table>
<footer>ARGUS · workspace /Volumes/Auxilary/Hermes/argus-20261208 · regenerated by
<code>python3 argus/report.py</code> from <code>data/argus.sqlite</code></footer>
</div>
<script>
const D = __DATA__;
const fmt = t => t == null ? "—" : new Date(t*1000).toISOString().slice(5,19).replace("T"," ");
document.getElementById("label").textContent = D.label;
const card = (v,l,alt) => `<div class="card${alt?" alt":""}"><b>${v}</b><span>${l}</span></div>`;
document.getElementById("cards").innerHTML =
  card(D.totals.events,"events ingested")+card(D.totals.sessions,"sessions")+
  card(D.by_kind.length,"event kinds")+card(D.runs.length,"ingestion runs");
document.getElementById("kinds").innerHTML =
  D.by_kind.map(k=>card(k.n,k.kind)).join("")+
  D.by_role.map(k=>card(k.n,"role · "+k.role,1)).join("");
const sel = document.getElementById("sess");
D.top_sessions.forEach(s=>{
  const o=document.createElement("option"); o.value=s.session_id;
  o.textContent=`${s.session_id.slice(0,20)} — ${s.n} events`; sel.appendChild(o);});
function drawTL(sid){
  const evs = D.timelines[sid]||[];
  document.getElementById("tl").innerHTML = evs.map(e=>
    `<div class="ev"><span class="t">${fmt(e.ts)}</span>`+
    `<span><span class="chip kind-${e.kind}">${e.kind}</span></span>`+
    `<span>${e.role?`<span class="chip role-${e.role}">${e.role}</span>`:""}</span>`+
    `<span class="x">${(e.text||"").replace(/&/g,"&amp;").replace(/</g,"&lt;")}`+
    (e.tool?` <span class="t">tool=${e.tool}</span>`:"")+`</span></div>`).join("");
}
sel.onchange = ()=>drawTL(sel.value);
if (D.top_sessions.length){ sel.value = D.top_sessions[0].session_id; drawTL(sel.value); }
document.getElementById("flags").innerHTML =
  Object.entries(D.flags).sort((a,b)=>b[1]-a[1])
  .map(([k,n])=>`<span class="flag">${k} × ${n}</span>`).join("");
document.getElementById("runs").innerHTML =
  "<tr><th>source</th><th>started (UTC)</th><th>seen</th><th>inserted</th>" +
  "<th>duplicate</th><th>watermark</th><th>status</th></tr>"+
  D.runs.map(r=>`<tr><td class="mono">${r.source}</td><td class="mono">${r.started_at.slice(0,19)}</td>`+
    `<td>${r.rows_seen}</td><td>${r.inserted}</td><td>${r.duplicate}</td>`+
    `<td class="mono">${r.watermark}</td>`+
    `<td><span class="pill ${r.status==="ok"?"ok":"err"}">${r.status}</span></td></tr>`).join("");
</script></body></html>
"""

if __name__ == "__main__":
    main()
