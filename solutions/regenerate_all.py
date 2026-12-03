"""Regenerate every gold file from the committed PDB data.

    python -m solutions.regenerate_all            # rewrite gold/
    python -m solutions.regenerate_all --out DIR  # write to DIR (CI diffs it against gold/)
"""
import argparse
import importlib
import json
from pathlib import Path

from runner.tasks import ROOT, load_all


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "gold"))
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for task in load_all():
        answer = importlib.import_module(f"solutions.{task['id']}").solve(ROOT / "data")
        (out / Path(task["gold"]).name).write_text(json.dumps(answer, indent=2, sort_keys=True) + "\n")
        print("gold:", task["id"])


if __name__ == "__main__":
    main()
