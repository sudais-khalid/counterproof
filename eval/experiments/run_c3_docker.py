"""Expanded C3 (supervisor review, Major comment 7): every pull request in its own container.

Each case runs ``scripts/c3_runner.py case`` inside a fresh container made from the prepared
image ``counterproof-eval:ready`` (the project installed for Linux), with no token or secret,
2 CPUs and 4 GB of memory, and the result written to eval/experiments/host_out/c3b/<mode>/.
Mode ``reconstruct`` rebuilds the project's environment from its own declarations; mode
``original`` repeats the first C3 install recipe on the same pull requests, so the effect of
the reconstruction can be measured on identical cases.

    python eval/experiments/run_c3_docker.py --mode reconstruct --jobs 3
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNNER = ROOT / "scripts" / "c3_runner.py"
MATRIX = ROOT / "eval" / "corpora" / "c3b" / "matrix.json"
HOST_OUT = ROOT / "eval" / "experiments" / "host_out" / "c3b"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["reconstruct", "original"], default="reconstruct")
    parser.add_argument("--jobs", type=int, default=3)
    parser.add_argument("--limit", type=int, default=None)
    args = parser.parse_args()
    specs = json.loads(MATRIX.read_text(encoding="utf-8"))[: args.limit]
    out_dir = HOST_OUT / args.mode
    out_dir.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, MSYS_NO_PATHCONV="1")

    def one(spec: dict) -> str:
        name = spec["id"].replace("/", "__").replace("#", "_")
        setup = out_dir / f"{name}.setup.json"
        if setup.exists():
            done = json.loads(setup.read_text(encoding="utf-8"))
            if done.get("cloned") or done.get("timeout"):
                return f"{spec['id']}: done before"
        flag = " --reconstruct" if args.mode == "reconstruct" else ""
        inner = (
            "cd /work/cp && .venv/bin/python scripts/c3_runner.py case "
            f'--spec "$SPEC" --workdir /tmp/case --out /out/{name}.json{flag}'
        )
        cname = "c3-" + "".join(ch if ch.isalnum() else "-" for ch in name)[:60]
        try:
            proc = subprocess.run(
                [
                    "docker",
                    "run",
                    "--rm",
                    "--name",
                    cname,
                    "--cpus",
                    "2",
                    "--memory",
                    "4g",
                    "-e",
                    "UV_HTTP_RETRIES=8",
                    "-e",
                    "UV_HTTP_TIMEOUT=120",
                    "-e",
                    f"SPEC={json.dumps(spec)}",
                    "-v",
                    f"{out_dir.as_posix()}:/out",
                    # the current runner, so a fix applies without rebuilding the image
                    "-v",
                    f"{RUNNER.as_posix()}:/work/cp/scripts/c3_runner.py:ro",
                    "counterproof-eval:ready",
                    "sh",
                    "-c",
                    inner,
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                env=env,
                timeout=2700,
                check=False,
            )
        except subprocess.TimeoutExpired:
            subprocess.run(["docker", "rm", "-f", cname], capture_output=True, check=False, env=env)
            (out_dir / f"{name}.setup.json").write_text(
                json.dumps(
                    {
                        "id": spec["id"],
                        "cloned": True,
                        "dependencies_installed": None,
                        "test_venv": None,
                        "eval_ran": False,
                        "timeout": True,
                        "log": ["case exceeded 45 minutes"],
                    }
                ),
                encoding="utf-8",
            )
            return f"{spec['id']}: timeout after 45 minutes"
        tail = (proc.stdout + proc.stderr)[-300:].replace("\n", " ")
        return f"{spec['id']}: exit {proc.returncode} {tail if proc.returncode else ''}"

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for line in pool.map(one, specs):
            print(line, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
