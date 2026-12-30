"""Calculate which dependency-closed tasks fit a fixed fanout budget."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

__version__ = "0.1.0"


def num(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("expected finite number")
    return float(value)


def integer(value, lo, hi):
    if isinstance(value, bool) or not isinstance(value, int) or not lo <= value <= hi:
        raise ValueError(f"expected integer between {lo} and {hi}")
    return value


def rows(data, key):
    value = data[key]
    if not isinstance(value, list) or any(not isinstance(row, dict) for row in value):
        raise ValueError(f"{key} must be a list of objects")
    return value


def report(ok, summary, details):
    return {"schema_version": 1, "ok": bool(ok), "summary": summary, "details": details}


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _constant(value):
    raise ValueError(f"invalid JSON constant: {value}")


PROJECT = "BranchBudgetAtlas"
TAGLINE = "Calculate which dependency-closed tasks fit a fixed fanout budget."


def _required_closure(tasks):
    """Collect each mandatory task and all shared prerequisites once."""
    pending = [name for name, (_, _, _, required) in tasks.items() if required]
    closure = set()
    while pending:
        name = pending.pop()
        if name not in closure:
            closure.add(name)
            pending.extend(tasks[name][2])
    return closure


def analyze(data, base_dir):
    import heapq

    budget = integer(data["budget"], 0, 10**12)
    m = {}
    for r in rows(data, "tasks"):
        k = r["id"]
        c = integer(r["cost"], 0, 10**12)
        p = integer(r["priority"], -(10**9), 10**9)
        ds = r["deps"]
        req = r.get("required", False)
        if (
            not isinstance(k, str)
            or not k
            or k in m
            or not isinstance(ds, list)
            or any(not isinstance(d, str) for d in ds)
            or len(set(ds)) != len(ds)
            or not isinstance(req, bool)
        ):
            raise ValueError("invalid task")
        m[k] = (c, p, ds, req)
    if not m or len(m) > 2000 or any(d not in m for _, _, ds, _ in m.values() for d in ds):
        raise ValueError("invalid graph")
    children = {k: [] for k in m}
    degree = {k: len(v[2]) for k, v in m.items()}
    for k, (_, _, ds, _) in m.items():
        for d in ds:
            children[d].append(k)
    topo = degree.copy()
    q = [k for k, v in topo.items() if v == 0]
    n = 0
    while q:
        k = q.pop()
        n += 1
        for v in children[k]:
            topo[v] -= 1
            if not topo[v]:
                q.append(v)
    if n != len(m):
        raise ValueError("cycle")
    mode = data.get("plan_mode", "priority")
    if mode not in ("priority", "required_first"):
        raise ValueError("plan_mode must be priority or required_first")
    required = _required_closure(m) if mode == "required_first" else set()

    def rank(name):
        return (name not in required, -m[name][1], name)

    ready = [rank(k) for k, d in degree.items() if d == 0]
    heapq.heapify(ready)
    done = set()
    trace = []
    remaining = budget
    while ready:
        _, _, k = heapq.heappop(ready)
        c = m[k][0]
        if c > remaining:
            continue
        remaining -= c
        done.add(k)
        trace.append({"task": k, "cost": c, "remaining": remaining})
        for d in children[k]:
            degree[d] -= 1
            if not degree[d]:
                heapq.heappush(ready, rank(d))
    skipped = []
    for k in sorted(m.keys() - done):
        blocked = sorted(set(m[k][2]) - done)
        skipped.append(
            {
                "task": k,
                "reason": "dependencies" if blocked else "insufficient_budget",
                "blocked_by": blocked,
                "required": m[k][3],
            }
        )
    unmet = [x["task"] for x in skipped if x["required"]]
    result = report(
        not unmet,
        {
            "tasks": len(m),
            "selected": len(done),
            "spent": budget - remaining,
            "remaining": remaining,
            "required_unmet": len(unmet),
        },
        {"trace": trace, "skipped": skipped, "required_unmet": unmet},
    )

    if mode == "required_first":
        cost = sum(m[k][0] for k in required)
        result["summary"].update(required_cost=cost, shortfall=max(0, cost - budget))
        result["details"]["required_closure"] = sorted(required)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=TAGLINE)
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("input", type=Path, help="UTF-8 JSON input")
    parser.add_argument("--json", action="store_true", help="machine-readable JSON")
    ns = parser.parse_args(argv)
    try:
        data = json.loads(
            ns.input.read_text(encoding="utf-8"),
            object_pairs_hook=_object,
            parse_constant=_constant,
        )
        if not isinstance(data, dict):
            raise ValueError("input must be JSON object")
        result = analyze(data, ns.input.parent)
        rendered = json.dumps(result, ensure_ascii=True, allow_nan=False, indent=2)
    except (ValueError, KeyError, TypeError, OverflowError, OSError, RecursionError) as exc:
        print(f"input error: {exc}", file=sys.stderr)
        return 2
    if ns.json:
        print(rendered)
    else:
        print(f"{PROJECT}  |  {'PASS' if result['ok'] else 'REVIEW'}")
        for key, val in result["summary"].items():
            print(f"  {key:<26} {val}")
        print("  use --json for diagnostic details")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
