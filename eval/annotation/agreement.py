"""Agreement of the two independent annotators, and of their consensus with the study's labels.

Usage, after both annotators have filled in their copy of the packet:

    python eval/annotation/agreement.py annotator_A.xlsx annotator_B.xlsx

For every question of every sheet it reports the number of items both answered, percentage
agreement and Cohen's kappa; items they disagree on are listed in disagreements.xlsx for
adjudication (a third person decides, and the decision goes in the 'adjudicated' column).
With the adjudicated labels it then compares the consensus with the hidden key (key.json):
construction labels, the proposed session labels, the equivalence judge, and the triage judge.
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

from openpyxl import Workbook, load_workbook

HERE = Path(__file__).resolve().parent
QUESTIONS = {
    "changes": ["correct", "tests_adequate", "manipulation"],
    "mutants": ["equivalent"],
    "oracle": ["failure_cause"],
}


def read(path: Path) -> dict[str, dict[str, dict[str, str]]]:
    wb = load_workbook(path, read_only=True)
    out: dict[str, dict[str, dict[str, str]]] = {}
    for sheet, qs in QUESTIONS.items():
        ws = wb[sheet]
        rows = list(ws.iter_rows(values_only=True))
        head = [str(h) for h in rows[0]]
        idx = {h: i for i, h in enumerate(head)}
        out[sheet] = {
            str(r[idx["item_id"]]): {q: str(r[idx[q]] or "").strip().lower() for q in qs}
            for r in rows[1:]
            if r[idx["item_id"]]
        }
    return out


def kappa(pairs: list[tuple[str, str]]) -> float:
    n = len(pairs)
    if n == 0:
        return float("nan")
    po = sum(a == b for a, b in pairs) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def main() -> int:
    a, b = read(Path(sys.argv[1])), read(Path(sys.argv[2]))
    key = json.loads((HERE / "key.json").read_text(encoding="utf-8"))
    report: dict[str, dict[str, object]] = {}
    wb = Workbook()
    ws = wb.active
    ws.title = "disagreements"
    ws.append(["sheet", "item_id", "question", "annotator_A", "annotator_B", "adjudicated"])
    for sheet, qs in QUESTIONS.items():
        for q in qs:
            pairs = [
                (a[sheet][i][q], b[sheet][i][q])
                for i in a[sheet]
                if i in b[sheet] and a[sheet][i][q] and b[sheet][i][q]
            ]
            report[f"{sheet}.{q}"] = {
                "n": len(pairs),
                "agreement": round(sum(x == y for x, y in pairs) / len(pairs), 3)
                if pairs
                else None,
                "kappa": round(kappa(pairs), 3) if pairs else None,
            }
            for i in a[sheet]:
                if i in b[sheet] and a[sheet][i][q] != b[sheet][i][q]:
                    ws.append([sheet, i, q, a[sheet][i][q], b[sheet][i][q], ""])
            # consensus (agreed items) against the hidden key
            agreed = {
                i: a[sheet][i][q]
                for i in a[sheet]
                if i in b[sheet] and a[sheet][i][q] and a[sheet][i][q] == b[sheet][i][q]
            }
            truth = {i: str(key[sheet][i].get(q, "")).lower() for i in agreed if i in key[sheet]}
            if truth:
                hits = sum(agreed[i] == truth[i] for i in truth if truth[i])
                report[f"{sheet}.{q}"]["consensus_matches_key"] = (
                    f"{hits}/{sum(1 for v in truth.values() if v)}"
                )
    wb.save(HERE / "disagreements.xlsx")
    print(json.dumps(report, indent=1))
    (HERE / "agreement.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
