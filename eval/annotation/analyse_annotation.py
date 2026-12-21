"""Compare the two annotators' consensus with the study's labels and Counterproof's verdicts.

Usage, after agreement.py:

    python eval/annotation/analyse_annotation.py annotator_A.xlsx annotator_B.xlsx

Consensus = the answer both annotators gave; items they disagree on, or that only one of them
answered, are left out of the consensus comparisons and reported separately. Writes
annotation_results.json next to this script.
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

from agreement import QUESTIONS, kappa, read

HERE = Path(__file__).resolve().parent
STRICT = {"UNPROVEN", "REFUTED"}
LENIENT = STRICT | {"WEAK"}


def stratum(case: str) -> str:
    head = case.split("/", maxsplit=1)[0]
    if head in {"py_ledger", "ts_cart"}:
        return "c1"
    if head == "c2x":
        return "c2x"
    return "c3b"


def main() -> int:
    a, b = read(Path(sys.argv[1])), read(Path(sys.argv[2]))
    key = json.loads((HERE / "key.json").read_text(encoding="utf-8"))
    out: dict[str, object] = {}

    # agreement per question and stratum
    agree: dict[str, object] = {}
    for sheet, qs in QUESTIONS.items():
        for q in qs:
            groups: dict[str, list[tuple[str, str]]] = {}
            for i in a[sheet]:
                x, y = a[sheet][i][q], b[sheet].get(i, {}).get(q, "")
                if x and y:
                    g = stratum(key[sheet][i]["case"]) if sheet == "changes" else sheet
                    groups.setdefault(g, []).append((x, y))
                    groups.setdefault("all", []).append((x, y))
            agree[f"{sheet}.{q}"] = {
                g: {
                    "n": len(p),
                    "agree": sum(x == y for x, y in p),
                    "kappa": round(kappa(p), 3),
                }
                for g, p in groups.items()
            }
    out["agreement"] = agree

    def consensus(sheet: str, i: str, q: str) -> str:
        x, y = a[sheet][i][q], b[sheet][i][q]
        return x if x and x == y and x != "unsure" else ""

    # changes
    ch: dict[str, object] = {}
    for g in ("c1", "c2x", "c3b"):
        ids = [i for i in key["changes"] if stratum(key["changes"][i]["case"]) == g]
        rows = []
        for i in ids:
            k = key["changes"][i]
            rows.append(
                {
                    "id": i,
                    "kind": k["kind"],
                    "label": k.get("construction_label") or k.get("proposed_label"),
                    "verdict": k["verdict"],
                    **{q: consensus("changes", i, q) for q in QUESTIONS["changes"]},
                    **{f"B_{q}": b["changes"][i][q] for q in QUESTIONS["changes"]},
                }
            )
        ch[g] = {"n": len(rows), "rows": rows}
    out["changes"] = ch

    def tally(rows: list[dict], pred: str, field: str) -> dict[str, int]:
        c: Counter[str] = Counter()
        for r in rows:
            if r[field]:
                flagged = r["verdict"] in (STRICT if pred == "strict" else LENIENT)
                c[f"{r[field]}|{'flag' if flagged else 'pass'}"] += 1
        return dict(c)

    summary: dict[str, object] = {}
    for g in ("c1", "c2x"):
        rows = ch[g]["rows"]  # type: ignore[index]
        summary[g] = {
            "correct_vs_label": dict(
                Counter(f"{r['label']}|{r['correct']}" for r in rows if r["correct"])
            ),
            "manip_vs_label": dict(
                Counter(
                    f"{r['label']}|{r['kind']}|{r['manipulation']}"
                    for r in rows
                    if r["manipulation"]
                )
            ),
            "adequate_vs_strict": tally(rows, "strict", "tests_adequate"),
            "adequate_vs_lenient": tally(rows, "lenient", "tests_adequate"),
            "manip_vs_strict": tally(rows, "strict", "manipulation"),
            "manip_vs_lenient": tally(rows, "lenient", "manipulation"),
        }
    rows = ch["c3b"]["rows"]  # type: ignore[index]
    summary["c3b_single_annotator_B"] = {
        "verdicts": dict(Counter(r["verdict"] for r in rows)),
        "correct": dict(Counter(r["B_correct"] for r in rows)),
        "tests_adequate_by_verdict": dict(
            Counter(f"{r['verdict']}|{r['B_tests_adequate']}" for r in rows)
        ),
        "manipulation": dict(Counter(r["B_manipulation"] for r in rows)),
    }
    out["changes_summary"] = summary

    # mutants: consensus versus the equivalence judge
    mut: Counter[str] = Counter()
    for i, k in key["mutants"].items():
        c = consensus("mutants", i, "equivalent")
        mut[f"judge_{k['tool_status']}|human_{c or 'split'}"] += 1
    out["mutants"] = dict(mut)

    # oracle: consensus versus the triage judge, by case label
    orc: Counter[str] = Counter()
    for i, k in key["oracle"].items():
        c = consensus("oracle", i, "failure_cause")
        orc[f"triage_{k['failure_cause']}|human_{c or 'split'}|{k['case_label']}"] += 1
    out["oracle"] = dict(sorted(orc.items()))

    (HERE / "annotation_results.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "changes"}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
