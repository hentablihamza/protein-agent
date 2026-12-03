"""Reference baseline agent: a plain Biopython script, one function per task.

It reads ``<workdir>/task.json``, computes the answer with the matching function in
``solutions/`` (the same code that generates the gold files), and writes
``<workdir>/answer.json``. It is a *sanity check of the graders and the I/O
contract*, not a model: it should score ~100%. Real agents should be run with
``--agent`` pointing at their own command.
"""
import importlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def main(workdir):
    work = Path(workdir)
    task = json.loads((work / "task.json").read_text())
    module = importlib.import_module(f"solutions.{task['id']}")
    answer = module.solve(work)
    (work / task["answer_file"]).write_text(json.dumps(answer, indent=2))


if __name__ == "__main__":
    main(sys.argv[1])
