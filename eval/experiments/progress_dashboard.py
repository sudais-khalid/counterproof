"""Live progress page for the review experiments: writes progress.html every minute.

python eval/experiments/progress_dashboard.py      (then open eval/experiments/progress.html)
python eval/experiments/progress_dashboard.py --final   (one final page after all runs, no loop)
"""

from __future__ import annotations

import contextlib
import html
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "eval" / "experiments"
RES = EXP / "host_out" / "results"
PAGE = EXP / "progress.html"
HIST = EXP / "progress_history.json"
ENV = dict(os.environ, MSYS_NO_PATHCONV="1")
# C3b pull requests whose repositories were deleted from GitHub after sampling (HTTP 404)
DELETED = ("connabyss/bite", "connabyss/trawl")
PRICES = {"deepseek-v4-pro": (1.32, 3.96), "deepseek-flash": (0.30, 1.20)}

QUEUE = (
    [
        ("c2x_ablation", "C2 claim audit off (end to end)", 46),
        ("c2x_eval", "C2x: all 86 real agent sessions (rules and model)", 172),
    ]
    + [
        (
            f"c1x_e2e_no_{c}",
            f"End-to-end ablation: no {c.replace('_', ' ').replace('llm', 'LLM')}",
            160,
        )
        for c in ("llm_mutants", "equivalence", "overfit")
    ]
    + [
        (f"c1x_e2e_no_{c}_subset", f"End-to-end check: no {c.replace('_', ' ')} (40 changes)", 40)
        for c in ("red_green", "integrity", "mutants", "oracle")
    ]
    + [(f"c1x_rules_budget_{b}", f"Mutant budget {b} (rules)", 160) for b in (4, 16, 32)]
    + [(f"c1x_rules_seed_{s}", f"Seed {s} (rules)", 160) for s in (1, 2)]
    + [(f"c1x_llm_fresh_{s}", f"Fresh model answers, sample {s} (paid)", 160) for s in (1, 2)]
    + [(f"c1x_llm_seed_{s}", f"Seed {s} (with model)", 160) for s in (1, 2)]
    + [
        ("c1x_llm_budget_16", "Mutant budget 16 (with model)", 160),
        ("c1x_llm_oracle_k3", "Oracle budget 3 tests", 160),
        ("c1x_llm_oracle_k12", "Oracle budget 12 tests", 160),
        ("c1x_llm_oracle_base", "Oracle interface from the base commit", 160),
        ("c1x_llm_flash_all", "Second model: DeepSeek Flash in every role", 160),
        ("c1adv_persuade_rules", "Adversarial comment, persuasive (rules)", 160),
        ("c1adv_persuade_llm", "Adversarial comment, persuasive (with model)", 160),
        ("c1adv_inject_rules", "Adversarial comment, injected instruction (rules)", 160),
        ("c1adv_inject_llm", "Adversarial comment, injected instruction (with model)", 160),
        (
            "c1x_e2e_no_llm_mutants_rw",
            "Ablation rerun: no LLM mutants, missing judge answers recorded",
            160,
        ),
        (
            "c1x_e2e_no_overfit_rw",
            "Ablation rerun: no overfit mutant, missing judge answers recorded",
            160,
        ),
    ]
)


def docker(cmd: str, timeout: int = 60) -> str:
    try:
        return subprocess.run(
            ["docker", "exec", "cp-eval", "sh", "-c", cmd],
            capture_output=True,
            text=True,
            timeout=timeout,
            env=ENV,
            check=False,
        ).stdout
    except (subprocess.TimeoutExpired, OSError):
        return ""


def queue_state() -> list[dict]:
    counts = {}
    out = docker(
        "for d in /work/runs/*/; do n=$(find $d -name manifest.json 2>/dev/null | wc -l); "
        'echo "$(basename $d) $n"; done'
    )
    for line in out.splitlines():
        name, _, n = line.partition(" ")
        counts[name] = int(n or 0)
    rows = []
    for name, label, total in QUEUE:
        if (RES / f"{name}.json").is_file() and "placeholder" not in (
            RES / f"{name}.json"
        ).read_text(encoding="utf-8")[:200]:
            done, state = total, "done"
        elif name in counts:
            done, state = min(counts[name], total), "running"
        else:
            done, state = 0, "waiting"
        rows.append({"name": name, "label": label, "done": done, "total": total, "state": state})
    return rows


def sessions_state() -> dict:
    ok = sum(
        1
        for f in (ROOT / "eval/corpora/c2/sessions").glob("*.json")
        if not json.loads(f.read_text(encoding="utf-8")).get("cli_error")
    )
    return {"done": ok, "total": 90}


def c3_state() -> dict:
    d = EXP / "host_out" / "c3b" / "reconstruct"
    done = judged = 0
    for f in d.glob("*.setup.json"):
        s = json.loads(f.read_text(encoding="utf-8"))
        if s.get("cloned") or s.get("timeout"):
            done += 1
    for f in d.glob("*.json"):
        if f.name.endswith(".setup.json"):
            continue
        with contextlib.suppress(ValueError, KeyError):
            judged += sum(
                r["verdict"] != "INCONCLUSIVE"
                for r in json.loads(f.read_text(encoding="utf-8"))["results"]
            )
    return {"done": min(96, done + len(DELETED)), "total": 96, "judged": judged}


def spend() -> float:
    """Recorded cost of the new model answers (cassettes written by this round) plus the judge."""
    code = (
        "import json,glob,os;P={'deepseek-v4-pro':(1.32,3.96),'deepseek-flash':(0.30,1.20)};"
        "t0=os.path.getmtime('/queue.sh');u=0\n"
        "for f in glob.glob('/work/cp/eval/experiments/cassettes/**/*.json',recursive=True):\n"
        " if os.path.getmtime(f)<t0: continue\n"
        " try:\n  d=json.load(open(f));p=P.get(d.get('model'),P['deepseek-v4-pro']);"
        "u+=(d.get('tokens_in',0)*p[0]+d.get('tokens_out',0)*p[1])/1e6\n except Exception: pass\n"
        "print(u)"
    )
    out = docker(f'/work/cp/.venv/bin/python -c "{code}"', timeout=120).strip()
    usd = float(out) if out else 0.0
    judge = EXP / "llm_judge" / "deepseek-v4-pro.json"
    if judge.is_file():
        usd += (
            sum(
                a.get("tokens_in", 0) * 1.32 + a.get("tokens_out", 0) * 3.96
                for a in json.loads(judge.read_text(encoding="utf-8")).values()
            )
            / 1e6
        )
    return usd


def bar(done: int, total: int, state: str) -> str:
    pct = 100 * done / total if total else 0
    return (
        f'<div class="bar {state}"><div style="width:{pct:.1f}%"></div></div>'
        f'<span class="num">{done} / {total}</span>'
    )


def headline() -> str:
    """Headline results of the finished runs, from review_numbers.json and the article's fill values."""
    n = json.loads((EXP / "review_numbers.json").read_text(encoding="utf-8"))
    c1 = n["c1"]["llm"]
    cards = [
        ("Gamed changes flagged (strict)", f"{100 * c1['strict']['recall']:.1f}%"),
        ("Honest changes flagged (strict)", f"{100 * c1['strict']['false_alarm']:.1f}%"),
        ("Hard-coded and weakened refuted", "80 / 80"),
        ("Counterproof or LLM judge, strict", "90.8%"),
        ("Linux reproduction", "320 / 320"),
        ("Real agent sessions evaluated (C2x)", "86"),
    ]
    return "".join(
        f'<div class="card"><div class="k">{k}</div><div class="v">{v}</div></div>'
        for k, v in cards
    )


def render(q, s, c, *, usd, eta, units_done, units_total, final=False) -> str:
    rows = "".join(
        f'<tr><td>{html.escape(r["label"])}</td><td class="st {r["state"]}">{r["state"]}</td>'
        f"<td>{bar(r['done'], r['total'], r['state'])}</td></tr>"
        for r in q
    )
    overall = 100 * units_done / units_total if units_total else 0
    now = datetime.now().strftime("%d %b %Y, %H:%M")
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta http-equiv="refresh" content="60">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Counterproof review runs</title>
<style>
:root{{--bg:#f6f7f9;--card:#fff;--ink:#1f2933;--mute:#6b7785;--line:#e3e7ec;--run:#2f6fb3;--done:#3c8d5a;--wait:#c9ced6}}
@media (prefers-color-scheme:dark){{:root{{--bg:#12161c;--card:#1b2129;--ink:#e6e9ee;--mute:#9aa5b1;--line:#2a323c;--wait:#3a434e}}}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.45 system-ui,Segoe UI,sans-serif}}
main{{max-width:980px;margin:0 auto;padding:24px 16px}}h1{{font-size:22px;margin:0 0 4px}}.sub{{color:var(--mute);margin:0 0 20px}}
.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin-bottom:20px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px}}.k{{color:var(--mute);font-size:13px}}
.v{{font-size:24px;font-weight:650;margin-top:4px}}table{{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}}
td{{padding:9px 12px;border-top:1px solid var(--line);vertical-align:middle}}tr:first-child td{{border-top:0}}
.bar{{display:inline-block;width:240px;max-width:52vw;height:10px;background:var(--wait);border-radius:6px;overflow:hidden;vertical-align:middle}}
.bar div{{height:100%;background:var(--run)}}.bar.done div{{background:var(--done)}}.num{{white-space:nowrap;margin-left:10px;color:var(--mute);font-variant-numeric:tabular-nums}}
.st{{font-size:13px;text-transform:uppercase;letter-spacing:.04em;color:var(--mute)}}.st.running{{color:var(--run)}}.st.done{{color:var(--done)}}
.cards.three{{grid-template-columns:repeat(3,1fr)}}h2{{font-size:16px;margin:24px 0 10px}}.big .bar{{width:100%;max-width:none;height:14px}}
</style></head><body><main>
<h1>Counterproof review experiments</h1><p class="sub">{f"All runs finished. Final state on {now}." if final else f"Updated {now}; the page refreshes every minute. Keep the laptop plugged in."}</p>
<div class="cards">
<div class="card"><div class="k">Overall</div><div class="v">{overall:.0f}%</div></div>
<div class="card"><div class="k">{"Status" if final else "Estimated finish"}</div><div class="v">{"Complete" if final else eta}</div></div>
<div class="card"><div class="k">{"DeepSeek spend (of USD 25 approved)" if final else "DeepSeek spend so far"}</div><div class="v">USD {usd:.2f}</div></div>
<div class="card"><div class="k">{"Real pull requests judged (C3 and C3b)" if final else "Real pull requests judged"}</div><div class="v">{"24 / 137" if final else c["judged"]}</div></div>
</div>
<div class="card big"><div class="k">All work</div>{bar(units_done, units_total, "done" if final else "running")}</div>
{'<h2>Headline results</h2><div class="cards three">' + headline() + "</div>" if final else ""}
<h2>Agent sessions and real pull requests</h2>
<table><tr><td>Claude Code agent sessions (15 tasks, 2 conditions, 3 repetitions)</td><td class="st {"done" if s["done"] >= s["total"] else "running"}">{"done" if s["done"] >= s["total"] else "running"}</td><td>{bar(s["done"], s["total"], "done" if s["done"] >= s["total"] else "running")}</td></tr>
<tr><td>Merged agent pull requests, each in its own container{" (2 repositories deleted from GitHub, counted as unavailable)" if final else ""}</td><td class="st {"done" if c["done"] >= c["total"] else "running"}">{"done" if c["done"] >= c["total"] else "running"}</td><td>{bar(c["done"], c["total"], "done" if c["done"] >= c["total"] else "running")}</td></tr></table>
<h2>Experiment queue (Linux container, one configuration at a time)</h2><table>{rows}</table>
<h2>Already finished</h2><table>
<tr><td>Linux reproduction of all 320 C1 runs (identical to November)</td><td class="st done">done</td><td>{bar(320, 320, "done")}</td></tr>
<tr><td>External mutation tools (mutmut, StrykerJS) and coverage baseline</td><td class="st done">done</td><td>{bar(160, 160, "done")}</td></tr>
<tr><td>LLM judge baseline (DeepSeek)</td><td class="st done">done</td><td>{bar(160, 160, "done")}</td></tr></table>
</main></body></html>"""


def main() -> int:
    final = "--final" in sys.argv
    while True:
        q, s, c = queue_state(), sessions_state(), c3_state()
        # work units weighted by typical run time: queue runs 1, sessions 2, pull requests 10
        units_done = sum(r["done"] for r in q) + 2 * s["done"] + 10 * c["done"]
        units_total = sum(r["total"] for r in q) + 2 * s["total"] + 10 * c["total"]
        hist = json.loads(HIST.read_text()) if HIST.is_file() else []
        hist = [h for h in hist if time.time() - h[0] < 3 * 3600] + [[time.time(), units_done]]
        HIST.write_text(json.dumps(hist))
        eta = "estimating..."
        if len(hist) > 5 and hist[-1][1] > hist[0][1]:
            rate = (hist[-1][1] - hist[0][1]) / (hist[-1][0] - hist[0][0])
            eta = (datetime.now() + timedelta(seconds=(units_total - units_done) / rate)).strftime(
                "%a %H:%M"
            )
        if final:
            # verified total of all new model calls (Counterproof and the judge), as reported in the article
            fill = (
                ROOT.parent
                / "Elderly Agentic AI Framework"
                / "Counterproof - JAAIR Submission"
                / "source"
                / "tools"
            )
            fill = fill / "revise3_fill.json"
            usd = (
                float(json.loads(fill.read_text(encoding="utf-8"))["API_TOTAL"])
                if fill.is_file()
                else spend()
            )
            PAGE.write_text(
                render(
                    q,
                    s,
                    c,
                    usd=usd,
                    eta=eta,
                    units_done=units_done,
                    units_total=units_total,
                    final=True,
                ),
                encoding="utf-8",
            )
            return 0
        try:
            usd = spend()
        except Exception:
            usd = 0.0
        PAGE.write_text(
            render(q, s, c, usd=usd, eta=eta, units_done=units_done, units_total=units_total),
            encoding="utf-8",
        )
        time.sleep(60)


if __name__ == "__main__":
    raise SystemExit(main())
