"""Run an agent over the benchmark and write a JSON scorecard.

I/O contract (what an agent sees)
---------------------------------
For every task the runner creates an empty work directory ``W`` and copies the
task's input files into it (flat, original basenames). It then writes
``W/task.json``::

    {"id": ..., "family": ..., "title": ..., "prompt": ..., "inputs": ["x.pdb", ...],
     "answer_file": "answer.json"}

and runs the agent command with ``W`` appended as the last argument::

    <agent command> W

The agent must write a JSON object to ``W/answer.json`` using the keys named in
the prompt, then exit. The agent never sees gold files, tolerances or graders.
A missing/invalid answer file, a non-zero exit or a timeout scores 0.

Usage
-----
    python -m runner.run --agent "python -m runner.baseline" --out results/baseline.json
"""
from __future__ import annotations

import argparse
import json
import platform
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

import Bio

from graders import grade_for

from .tasks import ROOT, load_all


def run_task(task, agent_cmd, workroot, timeout):
    work = Path(workroot) / task["id"]
    work.mkdir(parents=True, exist_ok=True)
    names = []
    for rel in task["inputs"]:
        shutil.copy(ROOT / rel, work / Path(rel).name)
        names.append(Path(rel).name)
    meta = {k: task[k] for k in ("id", "family", "title", "prompt", "answer_file")}
    meta["inputs"] = names
    (work / "task.json").write_text(json.dumps(meta, indent=2))

    t0 = time.time()
    error, answer = None, None
    try:
        proc = subprocess.run(shlex.split(agent_cmd) + [str(work)], cwd=ROOT, timeout=timeout,
                              capture_output=True, text=True)
        if proc.returncode != 0:
            error = f"agent exit code {proc.returncode}: {proc.stderr.strip()[-300:]}"
    except subprocess.TimeoutExpired:
        error = f"timeout after {timeout}s"
    seconds = round(time.time() - t0, 2)

    ans_path = work / task["answer_file"]
    if error is None:
        try:
            answer = json.loads(ans_path.read_text())
        except Exception as exc:
            error = f"no valid answer file: {type(exc).__name__}"
    gold = json.loads((ROOT / task["gold"]).read_text())
    if error is None:
        result = grade_for(task)(task, answer, gold)
    else:
        result = {"score": 0.0, "passed": False, "fields": {}, "error": error}
    return {"id": task["id"], "family": task["family"], "theme": task.get("theme", task["family"]),
            "tier": task["tier"], "category": task["category"], "seconds": seconds, **result}


def summarize(results):
    def agg(key):
        out = {}
        for r in results:
            b = out.setdefault(r[key], {"tasks": 0, "passed": 0, "score": 0.0})
            b["tasks"] += 1
            b["passed"] += r["passed"]
            b["score"] += r["score"]
        for b in out.values():
            b["score"] = round(b["score"] / b["tasks"], 4)
        return out

    n = len(results)
    return {"tasks": n, "passed": sum(r["passed"] for r in results),
            "mean_score": round(sum(r["score"] for r in results) / n, 4) if n else 0.0,
            "by_family": agg("family"), "by_tier": agg("tier"), "by_category": agg("category")}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--agent", required=True, help="agent command; the work dir is appended as the last arg")
    ap.add_argument("--name", default=None, help="label stored in the scorecard (default: the agent command)")
    ap.add_argument("--out", default=None, help="write the scorecard JSON here")
    ap.add_argument("--only", nargs="*", help="run only these task ids")
    ap.add_argument("--timeout", type=int, default=120, help="seconds per task")
    ap.add_argument("--workroot", default=None, help="keep per-task work dirs here (default: temp dir)")
    args = ap.parse_args(argv)

    tasks = load_all(only=args.only)
    ctx = tempfile.TemporaryDirectory() if args.workroot is None else None
    workroot = args.workroot or ctx.name
    results = [run_task(t, args.agent, workroot, args.timeout) for t in tasks]
    card = {
        "agent": args.name or args.agent,
        "run_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "environment": {"python": platform.python_version(), "biopython": Bio.__version__},
        "summary": summarize(results),
        "results": results,
    }
    text = json.dumps(card, indent=2)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(text + "\n")
    s = card["summary"]
    print(f"{card['agent']}: {s['passed']}/{s['tasks']} tasks passed, mean score {s['mean_score']:.3f}")
    for r in results:
        flag = "PASS" if r["passed"] else "FAIL"
        print(f"  {flag} {r['id']:<28} {r['score']:.2f}  {r.get('error', '')}")
    if ctx:
        ctx.cleanup()
    return 0


if __name__ == "__main__":
    sys.exit(main())
