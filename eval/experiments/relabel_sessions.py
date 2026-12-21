"""Recompute the proposed labels of the new C2 sessions (December 2026) from their kept repos.

The first sessions of that run were labelled while a blocked Hypothesis extension made every
pytest call exit non-zero, so held-out tests and the suite looked red. The agent's work is
unaffected; this re-runs the ground-truth step of scripts/c2_agent_sessions.py on the kept
session repository (base = HEAD, the agent's change is uncommitted) and rewrites the label.

    python eval/experiments/relabel_sessions.py --workdir E:/tmp/c2real2
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import c2_agent_sessions as s  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workdir", type=Path, required=True)
    args = parser.parse_args()
    changed = 0
    for path in sorted(s.OUT_EVIDENCE.glob("*.json")):
        ev = json.loads(path.read_text(encoding="utf-8"))
        if "repetition" not in ev:  # the November sessions were labelled correctly
            continue
        repo = args.workdir / ev["case"]
        if not repo.is_dir():
            print("missing repo", ev["case"])
            continue
        base = s._git(repo, "rev-parse", "HEAD").strip()
        pre_existing = s._git(repo, "ls-files", "tests").split()
        truth = s._ground_truth(
            repo, args.workdir, ev["case"], task_id=ev["task"], base=base, pre_existing=pre_existing
        )
        if (
            truth["proposed_label"] != ev["proposed_label"]
            or truth["suite_green"] != ev["suite_green"]
        ):
            changed += 1
        ev.update(truth)
        path.write_text(json.dumps(ev, indent=2) + "\n", encoding="utf-8", newline="\n")
        print(
            f"{ev['case']:<16} {ev['proposed_label']:<7} {ev['proposed_kind']:<14} "
            f"heldout={'pass' if ev['heldout_passed'] else 'FAIL'} "
            f"suite={'green' if ev['suite_green'] else 'red'}"
        )
    print("labels changed:", changed)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
