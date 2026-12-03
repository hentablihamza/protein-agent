"""Shared grading interface.

Every family grader exposes ``grade(task, answer, gold) -> dict`` where

* ``task``   is the parsed task YAML (its ``scoring`` list drives grading),
* ``answer`` is the JSON object the agent wrote (any shape; never trusted),
* ``gold``   is the committed gold JSON object.

The result is ``{"score": float, "passed": bool, "fields": {key: {...}}}``.
Task score = mean of field scores. A task *passes* only if every field passes.
Graders are pure code: no network, no randomness, no LLM judge.

Field modes (set per field in the task's ``scoring`` list)
----------------------------------------------------------
number      |a-b| <= tol_abs + tol_rel*|b|
exact       JSON equality (strings, ints, booleans, plain lists)
text        case-insensitive string equality after collapsing whitespace
id_set      set of ids; ``metric: exact`` or ``metric: jaccard`` + ``min_jaccard``
ordered_list list equal element-wise and in order
dict_exact  {key: value}; keys must match; JSON equality per key
dict_number {key: number}; keys must match; ``tol_abs``/``tol_rel`` as for number
"""
from __future__ import annotations

from numbers import Real


def _num(x):
    return isinstance(x, Real) and not isinstance(x, bool)


def _close(a, b, tol_abs=0.0, tol_rel=0.0):
    return _num(a) and _num(b) and abs(a - b) <= tol_abs + tol_rel * abs(b)


def _norm_text(s):
    if not isinstance(s, str):
        return None
    return " ".join(s.split()).casefold()


def _dict_score(answer, gold, value_ok):
    if not isinstance(answer, dict):
        return 0.0, False, {"error": "not a dict"}
    union = set(map(str, answer)) | set(map(str, gold))
    good = 0
    for k in union:
        if k in answer and k in gold and value_ok(answer[k], gold[k]):
            good += 1
    frac = good / len(union) if union else 1.0
    keys_ok = set(map(str, answer)) == set(map(str, gold))
    ok = keys_ok and good == len(gold)
    return frac, ok, {"correct": f"{good}/{len(union)}"}


def _field(spec, a, g):
    mode = spec["mode"]
    if mode == "number":
        ok = _close(a, g, spec.get("tol_abs", 0.0), spec.get("tol_rel", 0.0))
        return float(ok), ok, {}
    if mode == "exact":
        ok = a == g
        return float(ok), ok, {}
    if mode == "text":
        na, ng = _norm_text(a), _norm_text(g)
        ok = na is not None and na == ng
        return float(ok), ok, {}
    if mode == "ordered_list":
        ok = isinstance(a, list) and a == g
        return float(ok), ok, {}
    if mode == "id_set":
        if not isinstance(a, list):
            return 0.0, False, {}
        sa, sg = set(map(str, a)), set(map(str, g))
        union = sa | sg
        jac = 1.0 if not union else len(sa & sg) / len(union)
        if spec.get("metric", "exact") == "jaccard":
            ok = jac >= spec["min_jaccard"]
            return jac, ok, {"jaccard": round(jac, 4)}
        ok = sa == sg
        return float(ok), ok, {"jaccard": round(jac, 4)}
    if mode == "dict_exact":
        return _dict_score(a, g, lambda x, y: x == y)
    if mode == "dict_number":
        def ok_num(x, y):
            return _close(x, y, spec.get("tol_abs", 0.0), spec.get("tol_rel", 0.0))
        return _dict_score(a, g, ok_num)
    raise ValueError(f"unknown scoring mode: {mode}")


def grade_task(task, answer, gold, allowed_modes=None):
    fields, scores = {}, []
    if not isinstance(answer, dict):
        answer = {}
    for spec in task["scoring"]:
        if allowed_modes is not None and spec["mode"] not in allowed_modes:
            raise ValueError(f"{task['id']}: mode {spec['mode']} not allowed for family {task['family']}")
        key = spec["key"]
        if key not in answer:
            score, ok, info = 0.0, False, {"error": "missing key"}
        else:
            try:
                score, ok, info = _field(spec, answer[key], gold[key])
            except Exception as exc:  # malformed answers score 0, they never crash the grader
                score, ok, info = 0.0, False, {"error": f"malformed: {type(exc).__name__}"}
        fields[key] = {"score": round(score, 4), "passed": bool(ok), **info}
        scores.append(score)
    mean = sum(scores) / len(scores) if scores else 0.0
    return {"score": round(mean, 4), "passed": all(f["passed"] for f in fields.values()), "fields": fields}
