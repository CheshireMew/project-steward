#!/usr/bin/env python3
"""Derive audit scenarios before measurement and reconcile their evidence.

Reads one UTF-8 JSON object from a file or stdin. Never runs the target project.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from pathlib import Path

VARIANTS = {
    "repeat": ("repeat",),
    "stream": ("update", "burst", "settle"),
    "range": ("hit", "overlap", "miss", "resize", "return"),
    "switch": ("switch", "resume"),
    "combined": ("combined",),
}
LEVELS = ("unknown", "static", "isolated", "entry", "user")


def unique(pairs):
    data = {}
    for key, value in pairs:
        if key in data:
            raise ValueError("duplicate JSON key")
        data[key] = value
    return data


def require(ok, message):
    if not ok:
        raise ValueError(message)


def fields(obj, required, optional=()):
    require(isinstance(obj, dict) and set(required) <= obj.keys() <= set(required) | set(optional),
            f"expected fields {required} with optional {optional}")


def label(value):
    return isinstance(value, str) and bool(value.strip())


def number(value):
    return (type(value) is int or type(value) is float and math.isfinite(value)) and value >= 0


def plan(scope):
    fields(scope, ("revision", "operations"))
    operations = scope["operations"]
    require(label(scope["revision"]) and isinstance(operations, dict) and operations, "empty scope")
    scenarios = {}
    for key, op in sorted(operations.items()):
        require(re.fullmatch(r"[a-zA-Z0-9_-]+", key), "invalid operation id")
        fields(op, ("entry", "source", "variants"), ("checks",))
        require(label(op["entry"]) and label(op["source"]), key + ": entry and source required")
        variants = op["variants"]
        require(isinstance(variants, list) and all(label(v) and v in VARIANTS for v in variants)
                and len(set(variants)) == len(variants), key + ": invalid variants")
        cases = ["first", *(case for v in variants for case in VARIANTS[v])]
        if "stream" in variants and "range" in variants:
            cases.append("update_while_away")
        checks = op.get("checks", {})
        require(isinstance(checks, dict) and checks.keys() <= set(cases), key + ": unknown case")
        for case in cases:
            limits = checks.get(case, {})
            require(isinstance(limits, dict) and (limits or case not in checks), key + ": empty checks")
            for metric, bounds in limits.items():
                require(label(metric) and isinstance(bounds, list) and len(bounds) == 2
                        and number(bounds[0]) and (bounds[1] is None or
                        number(bounds[1]) and bounds[1] >= bounds[0]), key + ": invalid bounds")
            scenarios[key + "/" + case] = limits
    encoded = json.dumps([scope, scenarios], sort_keys=True, separators=(",", ":")).encode()
    return {"fingerprint": hashlib.sha256(encoded).hexdigest(), "scenarios": scenarios}


def check(document):
    fields(document, ("scope", "fingerprint", "evidence"))
    expected = plan(document["scope"])
    require(document["fingerprint"] == expected["fingerprint"], "scope changed since plan")
    cases, evidence = expected["scenarios"], document["evidence"]
    require(isinstance(evidence, dict) and evidence.keys() <= cases.keys(), "unexpected evidence")
    missing = sorted(cases.keys() - evidence.keys())
    levels = {level: [] for level in LEVELS}
    gaps, deviations = {}, {}
    for key, row in sorted(evidence.items()):
        require(isinstance(row, dict) and row.get("level") in LEVELS, key + ": invalid level")
        level = row["level"]
        levels[level].append(key)
        require(label(row.get("source")), key + ": evidence pointer required")
        if level in ("unknown", "static", "isolated"):
            fields(row, ("level", "source", "next"))
            require(label(row["next"]), key + ": missing follow-up")
            gaps[key] = [level]
            continue
        required = ("level", "source", "run", "input", "path", "result", "work")
        fields(row, required + (("elapsed_ms",) if level == "user" else ("next",)))
        require(all(label(row[f]) for f in ("run", "input", "path", "result")), key + ": trace required")
        work = row["work"]
        require(isinstance(work, dict) and work and all(label(m) and number(v) for m, v in work.items()),
                key + ": nonnegative finite work counters required")
        if level == "user":
            require(number(row["elapsed_ms"]), key + ": elapsed_ms required")
        else:
            require(label(row["next"]), key + ": missing user boundary")
            gaps[key] = ["entry"]
        for metric, (low, high) in cases[key].items():
            if metric not in work:
                gaps.setdefault(key, []).append("unmeasured:" + metric)
            elif work[metric] < low or high is not None and work[metric] > high:
                deviations.setdefault(key, {})[metric] = {"observed": work[metric], "bounds": [low, high]}
    return {"scope": "declared-scenarios-only", "fingerprint": expected["fingerprint"],
            "expected": len(cases), "missing": missing, "by_level": levels,
            "unverified": gaps, "deviations": deviations}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("plan", "check"))
    parser.add_argument("file", nargs="?", default="-")
    args = parser.parse_args()
    try:
        raw = sys.stdin.buffer.read() if args.file == "-" else Path(args.file).read_bytes()
        data = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique)
        result = plan(data) if args.action == "plan" else check(data)
    except (OSError, ValueError, RecursionError) as exc:
        print(json.dumps({"error": str(exc)}))
        return 2
    print(json.dumps(result, sort_keys=True))
    return int(any(result.get(k) for k in ("missing", "unverified", "deviations")))


if __name__ == "__main__":
    sys.exit(main())
