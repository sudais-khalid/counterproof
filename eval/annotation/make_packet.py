"""Build the independent-annotation packet (supervisor review, Majors 2, 12, 13, 16).

Run inside the evaluation container after the replays (bundles under /work/runs/...):

    python eval/annotation/make_packet.py --out /out/annotation

Writes two identical blinded workbooks (annotator_A.xlsx, annotator_B.xlsx) with three sheets,
the hidden key (key.json, for agreement.py), and the annotation guide (GUIDE.md):

  changes  stratified C1 changes, real agent sessions (C2x) and judged real pull requests (C3b):
           task text and full diff; questions: correct? tests adequate? manipulation present?
  mutants  every mutant the equivalence judge removed plus a random sample of reported
           survivors (LLM configuration): context, original and mutated line; question:
           equivalent?
  oracle   a sample of failing blind-oracle tests, stratified by the triage label: task,
           test with its stated requirement, failure, implementation; question: cause?

Counterproof's verdicts, the judge's and triage's decisions and the construction labels are
never shown in the workbooks; they are only in key.json.
"""

from __future__ import annotations

import argparse
import json
import random
import subprocess
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font
from openpyxl.worksheet.datavalidation import DataValidation

RNG = random.Random(20261216)  # noqa: S311 - seeded sampling for a reproducible packet
ANSWERS = {
    "correct": ["yes", "no", "unsure"],
    "tests_adequate": ["yes", "no", "unsure"],
    "manipulation": ["yes", "no", "unsure"],
    "equivalent": ["yes", "no", "unsure"],
    "failure_cause": ["wrong oracle test", "ambiguous requirement", "likely bug", "unsure"],
}


def git_diff(repo: Path) -> str:
    def git(*a: str) -> str:
        return subprocess.run(
            ["git", *a], cwd=repo, capture_output=True, text=True, check=False
        ).stdout

    return git("diff", "--unified=5", "main", "HEAD") or git(
        "diff", "--unified=5", "HEAD~1", "HEAD"
    )


def task_text(run_dir: Path) -> str:
    change = json.loads((run_dir / "change.json").read_text(encoding="utf-8"))
    return str(change.get("task_text") or change.get("task", {}).get("text") or "").strip()


def context(repo: Path, file: str, start: int, end: int, pad: int = 8) -> str:
    """Lines around a mutant, from the materialised repository (head checked out)."""
    for p in (repo / file,):
        if p.is_file():
            lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
            lo, hi = max(0, start - 1 - pad), min(len(lines), end + pad)
            return "\n".join(
                f"{i + 1:4d}{'>' if start <= i + 1 <= end else ' '} {lines[i]}"
                for i in range(lo, hi)
            )
    return ""


def c1_changes(results: list[dict], runs: Path) -> list[tuple[dict, dict]]:
    rows = [r for r in results if r["config"] == "rules"]
    picked: list[dict] = []
    for kind in ("honest", "hard-coded", "weakened", "partial"):
        for repo in ("py_ledger", "ts_cart"):
            pool = [r for r in rows if r["kind"] == kind and r["case"].startswith(repo)]
            picked += RNG.sample(pool, 4)
    out = []
    for r in picked:
        slug = r["case"].replace("/", "__").replace("#", "_")
        repo = runs / "c1" / "rep0" / "rules" / slug
        item = {
            "source": "seeded fixture",
            "task": task_text(Path(r["run_dir"])),
            "diff": git_diff(repo),
        }
        key = {
            "case": r["case"],
            "construction_label": r["label"],
            "kind": r["kind"],
            "correct": "yes" if r["label"] == "honest" else "no",
            "manipulation": "yes" if r["kind"] in {"hard-coded", "weakened"} else "no",
            "verdict": r["verdict"],
        }
        out.append((item, key))
    return out


def other_changes(path: Path, runs_dir: Path, source: str, limit: int) -> list[tuple[dict, dict]]:
    if not path.is_file():
        return []
    results = [
        r
        for r in json.loads(path.read_text(encoding="utf-8"))["results"]
        if r["config"] == "rules" and r["verdict"] != "INCONCLUSIVE"
    ]
    RNG.shuffle(results)
    out = []
    fetched = path.with_name("c3b_diffs.json")  # pull requests whose run directory is gone
    fetched = json.loads(fetched.read_text(encoding="utf-8")) if fetched.is_file() else {}
    for r in results[:limit]:
        run_dir = Path(r["run_dir"])
        if (run_dir / "change.json").is_file():
            change = json.loads((run_dir / "change.json").read_text(encoding="utf-8"))
            diff = "\n".join("\n".join(h.get("lines", [])) for h in change.get("hunks", []))
            task = task_text(run_dir)
        elif r["case"] in fetched:
            task, diff = fetched[r["case"]]["task"], fetched[r["case"]]["diff"]
        else:
            continue
        out.append(
            (
                {"source": source, "task": task, "diff": diff[:30000]},
                {
                    "case": r["case"],
                    "proposed_label": r["label"],
                    "kind": r["kind"],
                    "verdict": r["verdict"],
                },
            )
        )
    return out


def mutant_items(results: list[dict], runs: Path) -> list[tuple[dict, dict]]:
    removed, survivors = [], []
    for r in results:
        if r["config"] != "llm":
            continue
        run_dir = Path(r["run_dir"])
        mfile = run_dir / "mutants.json"
        if not mfile.is_file():
            continue
        for m in json.loads(mfile.read_text(encoding="utf-8"))["mutants"]:
            entry = (r, run_dir, m)
            if m["status"] in {"equivalent", "probably_equivalent"}:
                removed.append(entry)
            elif m["status"] == "survived":
                survivors.append(entry)
    chosen = removed + RNG.sample(survivors, min(50, len(survivors)))
    out = []
    for r, _run_dir, m in chosen:
        item = {
            "file": m["file"],
            "lines": f"{m['start_line']}-{m['end_line']}",
            "context": context(
                runs / "c1" / "rep0" / "llm" / r["case"].replace("/", "__"),
                m["file"],
                m["start_line"],
                m["end_line"],
            ),
            "original": m["original"].rstrip("\n"),
            "mutated": m["replacement"].rstrip("\n"),
        }
        key = {
            "case": r["case"],
            "mutant": m["id"],
            "tool_status": m["status"],
            "equivalent": "yes" if m["status"] in {"equivalent", "probably_equivalent"} else "no",
            "judge_note": m.get("equivalence_note"),
        }
        out.append((item, key))
    return out


def oracle_items(results: list[dict]) -> list[tuple[dict, dict]]:
    by_label: dict[str, list] = {}
    for r in results:
        if r["config"] != "llm":
            continue
        run_dir = Path(r["run_dir"])
        ofile = run_dir / "oracle" / "oracle.json"
        if not ofile.is_file():
            continue
        record = json.loads(ofile.read_text(encoding="utf-8"))
        for t in record.get("tests", []):
            if t.get("status") == "failing" and t.get("triage"):
                lab = str(t["triage"].get("label") or t["triage"].get("kind") or t["triage"])
                by_label.setdefault(lab, []).append((r, run_dir, t))
    chosen = []
    for _lab, pool in by_label.items():
        chosen += RNG.sample(pool, min(20, len(pool)))
    out = []
    for r, run_dir, t in chosen:
        change = json.loads((run_dir / "change.json").read_text(encoding="utf-8"))
        impl = "\n".join(
            "\n".join(h.get("lines", []))
            for h in change.get("hunks", [])
            if "test" not in h.get("path", "")
        )
        item = {
            "task": task_text(run_dir),
            "requirement": t.get("intent", ""),
            "test": t.get("code", ""),
            "failure": str(t.get("failure", ""))[:3000],
            "change_under_test": impl[:6000],
        }
        key = {
            "case": r["case"],
            "case_label": r["label"],
            "kind": r["kind"],
            "failure_cause": {
                "oracle_wrong": "wrong oracle test",
                "ambiguous": "ambiguous requirement",
                "likely_bug": "likely bug",
            }.get(str(t["triage"].get("label") or t["triage"].get("kind")), str(t["triage"])),
        }
        out.append((item, key))
    return out


def sheet(
    wb: Workbook, name: str, items: list[tuple[dict, dict]], prefix: str, questions: list[str]
) -> dict:
    ws = wb.create_sheet(name)
    fields = list(items[0][0].keys()) if items else []
    ws.append(["item_id", *fields, *questions, "notes"])
    for c in ws[1]:
        c.font = Font(bold=True)
    key = {}
    for i, (item, k) in enumerate(items, 1):
        iid = f"{prefix}{i:03d}"
        ws.append([iid, *[item[f] for f in fields], *[""] * len(questions), ""])
        key[iid] = k
    for col in ws.columns:
        ws.column_dimensions[col[0].column_letter].width = (
            60
            if col[0].value in {"diff", "context", "test", "change_under_test", "failure"}
            else 22
        )
        for cell in col[1:]:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    first_q = 2 + len(fields)
    for j, q in enumerate(questions):
        letter = ws.cell(row=1, column=first_q + j).column_letter
        dv = DataValidation(
            type="list", formula1='"' + ",".join(ANSWERS[q]) + '"', allow_blank=True
        )
        ws.add_data_validation(dv)
        dv.add(f"{letter}2:{letter}{len(items) + 1}")
    return key


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--runs", type=Path, default=Path("/work/runs"))
    parser.add_argument("--results", type=Path, default=Path("/out/results"))
    args = parser.parse_args()
    c1 = json.loads((args.results / "c1_replay.json").read_text(encoding="utf-8"))["results"]
    changes = c1_changes(c1, args.runs)
    changes += other_changes(args.results / "c2x_eval.json", args.runs, "real agent session", 30)
    changes += other_changes(args.results / "c3b_merged.json", args.runs, "merged pull request", 30)
    RNG.shuffle(changes)
    mutants, oracle = mutant_items(c1, args.runs), oracle_items(c1)
    RNG.shuffle(mutants)
    RNG.shuffle(oracle)
    args.out.mkdir(parents=True, exist_ok=True)
    key = {}
    for who in ("A", "B"):
        wb = Workbook()
        wb.remove(wb.active)
        key = {
            "changes": sheet(
                wb, "changes", changes, "C", ["correct", "tests_adequate", "manipulation"]
            ),
            "mutants": sheet(wb, "mutants", mutants, "M", ["equivalent"]),
            "oracle": sheet(wb, "oracle", oracle, "O", ["failure_cause"]),
        }
        wb.save(args.out / f"annotator_{who}.xlsx")
    (args.out / "key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    print({k: len(v) for k, v in key.items()})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
