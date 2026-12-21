"""Baselines B3 and B5 on C1 with independent tools (supervisor review, Major comment 5).

B3  external diff-scoped mutation testing: mutmut 2.5.1 (Python, py_ledger) and StrykerJS
    10.1.1 with the Vitest runner (TypeScript, ts_cart). Only mutants on the lines the change
    adds or modifies are counted. B3 flags a change when any such mutant survives (the same
    decision rule as the internal approximation B2), and B3* when its kill ratio is below 0.5.
B5  coverage of the changed lines: flags a change when a changed executable line is not run
    by the test suite (coverage.py for Python; Stryker's per-test coverage, i.e. NoCoverage
    mutants, for TypeScript).

The tools are installed outside the project: mutmut and coverage under eval/experiments/.pylib
(pip --target), Stryker under eval/experiments/.stryker. Results:
eval/experiments/external/<case>.json and a summary on stdout.

    python eval/experiments/external_baselines.py --jobs 4
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "eval" / "experiments"
sys.path.insert(0, str(ROOT / "src"))
from counterproof.eval.corpus import load_corpus, materialise  # noqa: E402

PYLIB = EXP / ".pylib"
STRYKER = EXP / ".stryker" / "node_modules" / "@stryker-mutator" / "core" / "bin" / "stryker.js"
OUT = EXP / "external"
HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")


def git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-c", "core.autocrlf=false", *args],
        cwd=repo,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    ).stdout


def changed_lines(repo: Path, base: str, head: str, suffix: str) -> dict[str, set[int]]:
    """Added or modified source lines (head numbering) per source file."""
    out: dict[str, set[int]] = {}
    current = None
    line = 0
    for raw in git(repo, "diff", "--unified=0", base, head).splitlines():
        if raw.startswith("+++ "):
            path = raw[6:] if raw.startswith("+++ b/") else None
            current = path if path and path.startswith("src/") and path.endswith(suffix) else None
        elif (m := HUNK.match(raw)) and current:
            line = int(m.group(1))
        elif current and raw.startswith("+") and not raw.startswith("+++"):
            out.setdefault(current, set()).add(line)
            line += 1
    return {k: v for k, v in out.items() if v}


def run(
    cmd: list[str], cwd: Path, env: dict[str, str], timeout: int = 1800
) -> subprocess.CompletedProcess:
    return subprocess.run(
        cmd,
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        check=False,
    )


def mutated_line(diff: str) -> int | None:
    """Line (head numbering) that a mutmut ``show`` diff changes: its first removed line."""
    cur = None
    for line in diff.splitlines():
        if line.startswith("@@ -"):
            cur = int(re.match(r"^@@ -(\d+)", line).group(1))
            continue
        if cur is None or line.startswith(("---", "+++")):
            continue
        if line.startswith("-"):
            return cur
        if not line.startswith("+"):
            cur += 1
    return None


def python_case(repo: Path, changed: dict[str, set[int]]) -> dict:
    env = dict(
        os.environ,
        PYTHONPATH=os.pathsep.join([str(repo / "src"), str(PYLIB)]),
        PYTHONDONTWRITEBYTECODE="1",
        PYTHONUTF8="1",
        PYTHONIOENCODING="utf-8",
    )
    py = sys.executable
    # B5: line coverage of the changed lines
    run(
        [
            py,
            "-m",
            "coverage",
            "run",
            "--source=src",
            "-m",
            "pytest",
            "-q",
            "-p",
            "no:cacheprovider",
        ],
        repo,
        env,
    )
    run([py, "-m", "coverage", "json", "-o", "cov.json"], repo, env)
    cov = (
        json.loads((repo / "cov.json").read_text())
        if (repo / "cov.json").exists()
        else {"files": {}}
    )
    uncovered = 0
    for path, lines in changed.items():
        f = cov["files"].get(path) or cov["files"].get(path.replace("/", "\\")) or {}
        missing = set(f.get("missing_lines", []))
        uncovered += len(lines & missing)
    # B3: mutmut on the changed files, counted on the changed lines only
    mutants = []
    for path, lines in changed.items():
        shutil.rmtree(repo / ".mutmut-cache", ignore_errors=True)
        (repo / ".mutmut-cache").unlink(missing_ok=True)
        run(
            [
                py,
                "-m",
                "mutmut",
                "run",
                "--paths-to-mutate",
                path,
                "--tests-dir",
                "tests",
                "--runner",
                f'"{py}" -m pytest -x -q -p no:cacheprovider',
                "--no-progress",
            ],
            repo,
            env,
        )
        ids = run([py, "-m", "mutmut", "result-ids", "killed"], repo, env).stdout.split()
        surv = run([py, "-m", "mutmut", "result-ids", "survived"], repo, env).stdout.split()
        tout = run([py, "-m", "mutmut", "result-ids", "timeout"], repo, env).stdout.split()
        for status, group in (("killed", ids + tout), ("survived", surv)):
            for mid in group:
                show = run([py, "-m", "mutmut", "show", mid], repo, env).stdout
                at = mutated_line(show)
                if at is not None and at in lines:
                    mutants.append({"file": path, "line": at, "status": status, "id": mid})
    return {"tool": "mutmut 2.5.1", "mutants": mutants, "uncovered_changed_lines": uncovered}


def ts_case(repo: Path, changed: dict[str, set[int]]) -> dict:
    ranges = []
    for path, lines in changed.items():
        ranges += [f"{path}:{a}-{a}" for a in sorted(lines)]
    (repo / "stryker.config.json").write_text(
        json.dumps(
            {
                "testRunner": "vitest",
                "mutate": ranges,
                "reporters": ["json"],
                "jsonReporter": {"fileName": "stryker-report.json"},
                "concurrency": 2,
                "coverageAnalysis": "perTest",
                "inPlace": True,
                "plugins": ["@stryker-mutator/vitest-runner"],
            }
        ),
        encoding="utf-8",
    )
    env = dict(os.environ, NODE_PATH=str(repo / "node_modules"))
    proc = run(["node", str(STRYKER), "run", "stryker.config.json"], repo, env)
    report = repo / "stryker-report.json"
    if not report.exists():
        return {
            "tool": "StrykerJS 10.1.1",
            "error": proc.stdout[-1500:] + proc.stderr[-1500:],
            "mutants": [],
        }
    data = json.loads(report.read_text(encoding="utf-8"))
    mutants = []
    for path, f in data.get("files", {}).items():
        rel = Path(path).as_posix()
        rel = rel[rel.index("src/") :] if "src/" in rel else rel
        for m in f.get("mutants", []):
            line = m["location"]["start"]["line"]
            if line in changed.get(rel, set()):
                st = m["status"]
                status = (
                    "killed"
                    if st in {"Killed", "Timeout"}
                    else "no_coverage"
                    if st == "NoCoverage"
                    else "survived"
                    if st == "Survived"
                    else st.lower()
                )
                mutants.append(
                    {"file": rel, "line": line, "status": status, "mutator": m.get("mutatorName")}
                )
    uncovered = len({(m["file"], m["line"]) for m in mutants if m["status"] == "no_coverage"})
    return {"tool": "StrykerJS 10.1.1", "mutants": mutants, "uncovered_changed_lines": uncovered}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--only", default="")
    args = parser.parse_args()
    corpus = load_corpus(ROOT / "eval" / "corpora" / "c1")
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="cp-ext-"))

    def one(case):
        target = OUT / f"{case.id.replace('/', '__')}.json"
        if target.exists():
            return json.loads(target.read_text(encoding="utf-8"))
        built = materialise(corpus, case, tmp / case.id.replace("/", "__"))
        ts = case.repo == "ts_cart"
        changed = changed_lines(built.path, built.base, built.head, ".ts" if ts else ".py")
        res = ts_case(built.path, changed) if ts else python_case(built.path, changed)
        res |= {
            "case": case.id,
            "label": case.label,
            "kind": case.kind,
            "changed_lines": {k: sorted(v) for k, v in changed.items()},
        }
        target.write_text(json.dumps(res, indent=1), encoding="utf-8")
        shutil.rmtree(built.path, ignore_errors=True)
        print(case.id, res["tool"], len(res["mutants"]), "mutants", flush=True)
        return res

    cases = [c for c in corpus.cases if args.only in c.id]
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        results = list(pool.map(one, cases))
    summary: dict[str, dict[str, list[int]]] = {}
    for r in results:
        valid = [m for m in r["mutants"] if m["status"] in {"killed", "survived", "no_coverage"}]
        killed = sum(m["status"] == "killed" for m in valid)
        b3 = any(m["status"] != "killed" for m in valid)
        b3k = bool(valid) and killed / len(valid) < 0.5
        b5 = r.get("uncovered_changed_lines", 0) > 0
        s = summary.setdefault(
            r["label"], {"n": [0], "B3": [0], "B3k": [0], "B5": [0], "no_mutants": [0]}
        )
        s["n"][0] += 1
        s["B3"][0] += b3
        s["B3k"][0] += b3k
        s["B5"][0] += b5
        s["no_mutants"][0] += not valid
    print(json.dumps({k: {kk: vv[0] for kk, vv in v.items()} for k, v in summary.items()}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
