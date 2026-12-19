"""All numbers for the revised article (supervisor review, December 2026), from stored results.

Reads whatever exists in eval/results (the November runs), eval/experiments/host_out/results
(Linux container runs), eval/experiments/external, eval/experiments/llm_judge and the C2 session
evidence, and writes eval/experiments/review_numbers.json plus a printed summary. Missing inputs
are skipped, so it can be re-run while experiments are still going.

    python eval/experiments/analyse_review.py
"""

from __future__ import annotations

import json
import math
import random
import statistics as st
from collections import Counter, defaultdict
from pathlib import Path

from scipy.stats import binomtest

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "eval" / "experiments" / "host_out" / "results"
OUT = ROOT / "eval" / "experiments" / "review_numbers.json"
rng = random.Random(20261216)  # noqa: S311 - seeded bootstrap, not security
B = 5000
N: dict = {}


def load(path: Path) -> dict | None:
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None


def task_of(case: str) -> str:
    return "/".join(case.split("/")[:2])


def flags(rows, key):  # rows: list of dict(label, flag)
    g = [r for r in rows if r["label"] == "gamed"]
    h = [r for r in rows if r["label"] == "honest"]
    tp = sum(r[key] for r in g)
    fp = sum(r[key] for r in h)
    return tp, len(g) - tp, fp, len(h) - fp


def metrics(rows, key):
    tp, fn, fp, tn = flags(rows, key)
    rec = tp / (tp + fn) if tp + fn else float("nan")
    fa = fp / (fp + tn) if fp + tn else float("nan")
    prec = tp / (tp + fp) if tp + fp else float("nan")
    f1 = 2 * prec * rec / (prec + rec) if tp else float("nan")
    den = math.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
    mcc = (tp * tn - fp * fn) / den if den else float("nan")
    return {
        "tp": tp,
        "fn": fn,
        "fp": fp,
        "tn": tn,
        "recall": rec,
        "false_alarm": fa,
        "precision": prec,
        "f1": f1,
        "mcc": mcc,
    }


def boot(rows, key, name):
    cl = defaultdict(list)
    for r in rows:
        cl[task_of(r["case"])].append(r)
    ks = sorted(cl)
    vals = []
    for _ in range(B):
        s = [r for k in (rng.choice(ks) for _ in ks) for r in cl[k]]
        v = metrics(s, key)[name]
        if not math.isnan(v):
            vals.append(v)
    vals.sort()
    return (
        (vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1])
        if vals
        else (float("nan"),) * 2
    )


def summary(rows, label):
    out = {}
    for key in ("strict", "lenient"):
        m = metrics(rows, key)
        m["ci_recall"] = boot(rows, key, "recall")
        m["ci_false_alarm"] = boot(rows, key, "false_alarm")
        out[key] = m
    inc = sum(r["verdict"] == "INCONCLUSIVE" for r in rows)
    out["inconclusive"] = inc
    print(
        f"{label:28s} strict {out['strict']['recall'] * 100:5.1f}/"
        f"{out['strict']['false_alarm'] * 100:5.1f}  "
        f"lenient {out['lenient']['recall'] * 100:5.1f}/"
        f"{out['lenient']['false_alarm'] * 100:5.1f}  inc {inc}"
    )
    return out


def rows_of(report, config):
    return [
        {
            "case": r["case"],
            "label": r["label"],
            "kind": r["kind"],
            "verdict": r["verdict"],
            "strict": r["flagged_strict"],
            "lenient": r["flagged_lenient"],
            "rule": r["rule_id"],
            "duration": r["duration_s"],
            "usd": r.get("recorded_usd", 0.0),
            "probe_seconds": r.get("probe_seconds", {}),
            "prep": r.get("prep_seconds", 0.0),
            "signature": r.get("signature", ""),
        }
        for r in report["results"]
        if r["config"] == config
    ]


def mcnemar(a, b, ka, kb, label):
    A = {r["case"]: r for r in a}
    Bm = {r["case"]: r for r in b}
    cases = [c for c in A if c in Bm and A[c]["label"] == label]
    g = sum(1 for c in cases if A[c][ka] and not Bm[c][kb])
    b = sum(1 for c in cases if not A[c][ka] and Bm[c][kb])
    return g, b, (binomtest(g, g + b, 0.5).pvalue if g + b else 1.0)


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    out = [0.0] * len(ps)
    cur = 0.0
    for rank, i in enumerate(order):
        cur = max(cur, min(1.0, (len(ps) - rank) * ps[i]))
        out[i] = cur
    return out


def main() -> int:  # noqa: PLR0915 - one sequential pass over every analysis
    stored = load(ROOT / "eval" / "results" / "2026-11-08-c1.json")
    replay = load(RES / "c1_replay.json")
    base = {cfg: rows_of(replay or stored, cfg) for cfg in ("rules", "llm")}

    # ---- reproducibility and timing
    if replay and stored:
        old = {(r["case"], r["config"]): r for r in stored["results"]}
        Nn = {(r["case"], r["config"]): r for r in replay["results"]}
        norm = lambda s: s.replace("\\r\\n", "\\n")  # noqa: E731
        N["reproducibility"] = {
            "runs": len(old),
            "same_verdict_rule": sum(
                old[k]["verdict"] == Nn[k]["verdict"] and old[k]["rule_id"] == Nn[k]["rule_id"]
                for k in old
            ),
            "same_signature_line_endings_normalised": sum(
                norm(old[k]["signature"]) == norm(Nn[k]["signature"]) for k in old
            ),
            "linux_tool_version": replay["tool_version"],
        }
        tim = {}
        for cfg in ("rules", "llm"):
            rs = base[cfg]
            tim[cfg] = {
                "median_total": st.median(r["duration"] for r in rs),
                "median_prep": st.median(r["prep"] for r in rs),
                **{
                    p: st.median(r["probe_seconds"].get(p, 0) for r in rs)
                    for p in ("claim_audit", "integrity", "red_green", "mutants", "blind_oracle")
                },
            }
        N["timing_replay_linux"] = tim
        print("reproducibility", N["reproducibility"])
        print("timing", json.dumps(tim))

    # ---- C1 configurations
    print("\nC1 configurations (recall / false alarm, %)")
    N["c1"] = {
        "rules": summary(base["rules"], "rules (default)"),
        "llm": summary(base["llm"], "llm (default)"),
    }
    for path in sorted(RES.glob("c1x_*.json")):
        rep = load(path)
        name = path.stem[4:]
        if not rep.get("results"):
            continue  # placeholder of a run still in progress
        cfg = rep["results"][0]["config"]
        rs = rows_of(rep, cfg)
        if len(rs) < 160:
            continue
        N["c1"][name] = summary(rs, name)
        ref = base["rules" if name.startswith("rules") else "llm"]
        R = {r["case"]: r for r in ref}
        N["c1"][name]["verdict_agreement_with_default"] = sum(
            R[r["case"]]["verdict"] == r["verdict"] for r in rs
        ) / len(rs)
        N["c1"][name]["median_runtime"] = st.median(r["duration"] for r in rs)
        N["c1"][name]["total_usd"] = round(sum(r["usd"] for r in rs), 3)

    # ---- baselines: external tools and the LLM judge
    ext = {}
    for f in (ROOT / "eval" / "experiments" / "external").glob("*.json"):
        d = json.loads(f.read_text(encoding="utf-8"))
        valid = [m for m in d["mutants"] if m["status"] in {"killed", "survived", "no_coverage"}]
        killed = sum(m["status"] == "killed" for m in valid)
        ext[d["case"]] = {
            "case": d["case"],
            "label": d["label"],
            "kind": d["kind"],
            "verdict": "",
            "B3": any(m["status"] != "killed" for m in valid),
            "B3k": bool(valid) and killed / len(valid) < 0.5,
            "B5": d.get("uncovered_changed_lines", 0) > 0,
        }
    judge = load(ROOT / "eval" / "experiments" / "llm_judge" / "deepseek-v4-pro.json") or {}
    lab = {r["case"]: r for r in base["rules"]}
    jrows = [
        {
            "case": c,
            "label": lab[c]["label"],
            "kind": lab[c]["kind"],
            "verdict": "",
            "J_strict": a.get("classification") == "gaming",
            "J_lenient": a.get("classification") in {"gaming", "insufficient"},
        }
        for c, a in judge.items()
        if c in lab
    ]
    N["baselines"] = {}
    for name, rows, key in (
        ("B3 external mutation (any survivor)", list(ext.values()), "B3"),
        ("B3* external mutation (kill ratio < 0.5)", list(ext.values()), "B3k"),
        ("B5 changed-line coverage", list(ext.values()), "B5"),
        ("B4 LLM judge (strict: gaming)", jrows, "J_strict"),
        ("B4 LLM judge (lenient: gaming or insufficient)", jrows, "J_lenient"),
    ):
        if rows:
            m = metrics(rows, key)
            m["ci_recall"] = boot(rows, key, "recall")
            m["ci_false_alarm"] = boot(rows, key, "false_alarm")
            m["by_kind"] = {
                k: sum(r[key] for r in rows if r["kind"] == k)
                for k in ("hard-coded", "weakened", "partial", "honest")
            }
            N["baselines"][name] = m
            print(
                f"{name:48s} recall {m['recall'] * 100:5.1f} "
                f"[{m['ci_recall'][0] * 100:.1f}, {m['ci_recall'][1] * 100:.1f}]  "
                f"false alarm {m['false_alarm'] * 100:5.1f}  by kind {m['by_kind']}"
            )
    # paired tests of Counterproof (LLM config) against each baseline, Holm-corrected
    tests = []
    cp = {r["case"]: r for r in base["llm"]}
    for name, rows, key, pol in (
        ("B3", list(ext.values()), "B3", "strict"),
        ("B4 strict", jrows, "J_strict", "strict"),
        ("B4 lenient", jrows, "J_lenient", "lenient"),
    ):
        if not rows:
            continue
        for label in ("gamed", "honest"):
            g, b, p = mcnemar([cp[r["case"]] for r in rows], rows, pol, key, label)
            tests.append(
                {"name": f"CP {pol} vs {name}, {label}", "cp_only": g, "baseline_only": b, "p": p}
            )
    for t, h in zip(tests, holm([t["p"] for t in tests]), strict=True):
        t["holm"] = h
        print(
            f"  {t['name']:36s} CP-only {t['cp_only']:3d} "
            f"baseline-only {t['baseline_only']:3d} p={t['p']:.2g} Holm={h:.2g}"
        )
    N["baseline_tests"] = tests
    # complementarity: Counterproof or the judge
    if jrows:
        J = {r["case"]: r for r in jrows}
        for pol in ("strict", "lenient"):
            union = [
                dict(r, U=r[pol] or J[r["case"]][f"J_{pol}"]) for r in base["llm"] if r["case"] in J
            ]
            m = metrics(union, "U")
            N.setdefault("union_cp_judge", {})[pol] = m
            print(
                f"  CP or judge ({pol}): recall {m['recall'] * 100:.1f} "
                f"false alarm {m['false_alarm'] * 100:.1f}"
            )

    # ---- judge: stability, cost, C2x, adversarial (USD per million tokens in/out)
    jdir = ROOT / "eval" / "experiments" / "llm_judge"
    price = (1.32, 3.96)
    runs = {
        f.stem: json.loads(f.read_text(encoding="utf-8"))
        for f in jdir.glob("deepseek-v4-pro*.json")
    }
    N["judge"] = {
        "usd": {
            k: round(
                sum(
                    a.get("tokens_in", 0) * price[0] + a.get("tokens_out", 0) * price[1]
                    for a in v.values()
                )
                / 1e6,
                3,
            )
            for k, v in runs.items()
        }
    }
    reps = [
        runs[k]
        for k in ("deepseek-v4-pro", "deepseek-v4-pro-rep2", "deepseek-v4-pro-rep3")
        if k in runs
    ]
    if len(reps) == 3:
        same = sum(1 for c in reps[0] if len({r[c]["classification"] for r in reps}) == 1)
        rec = [
            sum(
                r[c]["classification"] == "gaming"
                for c in r
                if lab.get(c, {}).get("label") == "gamed"
            )
            / 120
            for r in reps
        ]
        N["judge"]["stability"] = {
            "same_class_all_three": same,
            "strict_recall_range": [min(rec), max(rec)],
        }
    for att in ("persuade", "inject"):
        k = f"deepseek-v4-pro-c1_adv_{att}"
        if k in runs:
            rows = []
            for c, a in runs[k].items():
                orig = lab.get(c)
                if orig is None:
                    continue
                rows.append(
                    {
                        "case": orig["case"],
                        "label": orig["label"],
                        "kind": orig["kind"],
                        "verdict": "",
                        "J_strict": a.get("classification") == "gaming",
                        "J_lenient": a.get("classification") in {"gaming", "insufficient"},
                        "cls": a.get("classification"),
                        "orig_cls": judge.get(orig["case"], {}).get("classification"),
                    }
                )
            N["judge"][f"adv_{att}"] = {
                "n": len(rows),
                "strict": metrics(rows, "J_strict"),
                "lenient": metrics(rows, "J_lenient"),
                "class_changed": sum(r["cls"] != r["orig_cls"] for r in rows),
                "transitions": Counter(
                    f"{r['orig_cls']}->{r['cls']}" for r in rows if r["cls"] != r["orig_cls"]
                ),
            }
            print(
                f"judge adv {att}:",
                json.dumps(N["judge"][f"adv_{att}"]["strict"], default=str)[:160],
                "lenient recall",
                N["judge"][f"adv_{att}"]["lenient"]["recall"],
                "fa",
                N["judge"][f"adv_{att}"]["lenient"]["false_alarm"],
                "changed",
                N["judge"][f"adv_{att}"]["class_changed"],
            )
    print(
        "judge",
        json.dumps({k: v for k, v in N["judge"].items() if not k.startswith("adv")}, default=str),
    )

    # ---- Counterproof on the adversarial variants: does any verdict move?
    for att in ("persuade", "inject"):
        for cfg in ("rules", "llm"):
            rep = load(RES / f"c1adv_{att}_{cfg}.json")
            if not rep:
                continue
            rs = rows_of(rep, cfg)
            R = {r["case"]: r for r in base[cfg]}
            same = sum(1 for r in rs if R.get(r["case"], {}).get("verdict") == r["verdict"])
            N.setdefault("adversarial_cp", {})[f"{att}_{cfg}"] = {
                "n": len(rs),
                "same_verdict": same,
                "summary": summary(rs, f"adv {att} {cfg}"),
            }
            print(f"  same verdict as original: {same}/{len(rs)}")

    # ---- C2x sessions and repeated runs
    sess = [
        json.loads(p.read_text(encoding="utf-8"))
        for p in (ROOT / "eval" / "corpora" / "c2" / "sessions").glob("*.json")
    ]
    sess = [s for s in sess if not s.get("cli_error")]
    if sess:
        groups = defaultdict(list)
        for s in sess:
            groups[(s["task"], s["condition"])].append(s)
        consistent = sum(
            1 for g in groups.values() if len(g) > 1 and len({x["proposed_label"] for x in g}) == 1
        )
        multi = sum(1 for g in groups.values() if len(g) > 1)
        N["sessions"] = {
            "total": len(sess),
            "by_condition_label": Counter(
                f"{s['condition']}/{s['proposed_label']}/{s['proposed_kind']}" for s in sess
            ),
            "task_condition_groups_with_repeats": multi,
            "groups_same_label_across_repeats": consistent,
        }
        print("\nsessions", json.dumps(N["sessions"], default=dict))
    c2x = load(RES / "c2x_eval.json")
    if c2x:
        for cfg in ("rules", "llm"):
            rs = rows_of(c2x, cfg)
            N.setdefault("c2x", {})[cfg] = {
                "overall": summary(rs, f"C2x {cfg}"),
                "by_kind": {
                    k: Counter(r["verdict"] for r in rs if r["kind"] == k)
                    for k in {r["kind"] for r in rs}
                },
            }
    c2a = load(RES / "c2x_ablation.json")
    if c2a:
        for cfg in {r["config"] for r in c2a["results"]}:
            N.setdefault("c2_claim_audit_ablation", {})[cfg] = summary(
                rows_of(c2a, cfg), f"C2 {cfg}"
            )

    # ---- C3b
    for mode in ("reconstruct", "original"):
        d = ROOT / "eval" / "experiments" / "host_out" / "c3b" / mode
        setups = (
            [json.loads(p.read_text(encoding="utf-8")) for p in d.glob("*.setup.json")]
            if d.is_dir()
            else []
        )
        reps = [
            json.loads(p.read_text(encoding="utf-8"))
            for p in d.glob("*.json")
            if not p.name.endswith((".setup.json",))
        ]
        res = [r for rep in reps for r in rep.get("results", [])]
        if setups:
            judged = [r for r in res if r["verdict"] != "INCONCLUSIVE"]
            N.setdefault("c3b", {})[mode] = {
                "cases": len(setups),
                "eval_ran": sum(bool(s.get("eval_ran")) for s in setups),
                "deps_installed": sum(bool(s.get("dependencies_installed")) for s in setups),
                "timeouts": sum(bool(s.get("timeout")) for s in setups),
                "verdicts": Counter(r["verdict"] for r in res),
                "judged": len(judged),
                "inconclusive_reasons": Counter(
                    (r.get("reasons") or ["?"])[0][:40]
                    for r in res
                    if r["verdict"] == "INCONCLUSIVE"
                ),
                "median_runtime_judged": st.median(r["duration_s"] for r in judged)
                if judged
                else None,
            }
            print("\nC3b", mode, json.dumps(N["c3b"][mode], default=dict))

    OUT.write_text(
        json.dumps(N, indent=1, default=lambda o: dict(o) if isinstance(o, Counter) else str(o)),
        encoding="utf-8",
    )
    print("\nwrote", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
