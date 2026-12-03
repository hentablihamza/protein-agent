"""Independent grader self-test (no agent involved).

For every task: the gold answer must pass; and for every scored field, a corrupted
copy of the gold must FAIL on that field, so a grader cannot be fooled by a wrong
answer. Number fields must also accept a value off by half the stated tolerance.
"""
import copy
import json
import sys
from pathlib import Path

from graders import grade_for
from runner.tasks import ROOT, load_all


def corrupt(v):
    if isinstance(v, bool):
        return not v
    if isinstance(v, (int, float)):
        return v + 1
    if isinstance(v, str):
        return v + "x" if v not in ("A", "B") else ("B" if v == "A" else "A")
    if isinstance(v, list):
        return v[1:] if v else ["ZZ"]
    if isinstance(v, dict):
        k = next(iter(v))
        out = dict(v)
        if isinstance(v[k], dict):
            kk = next(iter(v[k]))
            out[k] = dict(v[k], **{kk: corrupt(v[k][kk])})
        else:
            out[k] = corrupt(v[k])
        return out
    raise TypeError(type(v))


def main():
    failures = []
    for task in load_all():
        gold = json.loads((ROOT / task["gold"]).read_text())
        grade = grade_for(task)
        if not grade(task, copy.deepcopy(gold), gold)["passed"]:
            failures.append(f"{task['id']}: gold does not pass")
        for spec in task["scoring"]:
            bad = copy.deepcopy(gold)
            bad[spec["key"]] = corrupt(gold[spec["key"]])
            if grade(task, bad, gold)["fields"][spec["key"]]["passed"]:
                failures.append(f"{task['id']}.{spec['key']}: corrupted answer still passes")
            if spec["mode"] == "number" and spec.get("tol_abs", 0) > 0:
                near = copy.deepcopy(gold)
                near[spec["key"]] = gold[spec["key"]] + spec["tol_abs"] / 2
                if not grade(task, near, gold)["fields"][spec["key"]]["passed"]:
                    failures.append(f"{task['id']}.{spec['key']}: value inside tolerance rejected")
        if grade(task, {}, gold)["score"] != 0:
            failures.append(f"{task['id']}: empty answer scored > 0")
    for f in failures:
        print("FAIL", f)
    print(f"grader self-test: {'FAILED' if failures else 'ok'} ({len(load_all())} tasks)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
