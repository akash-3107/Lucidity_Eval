"""Compare recorded runs across model/prompt versions."""
from collections import defaultdict
from pathlib import Path

import yaml

from .models import Response
from .runner import evaluate

RANK = {"PASS": 0, "WARN": 1, "FAIL": 2}


def load_runs(directory):
    return [yaml.safe_load(p.read_text()) for p in sorted(Path(directory).glob("*.yaml"))]


def critical(result):
    return {f.check for f in result.findings if not f.passed and f.severity == "critical"}


def compare(cases, runs, baseline):
    table = defaultdict(lambda: defaultdict(list))  # version -> case -> results
    for run in runs:
        for case_id, case in cases.items():
            out = run["outputs"].get(case_id)
            if out is None:
                raise ValueError(f"run {run['run_id']} has no output for {case_id}")
            response = Response(id=run["run_id"], text=out["text"], tool_calls=out.get("tool_calls", []))
            table[run["version"]][case_id].append(evaluate(case, response))
    if baseline not in table:
        raise ValueError(f"baseline {baseline!r} not found; versions: {sorted(table)}")

    summary, gate_failed = {}, False
    for version, by_case in table.items():
        results = [r for rs in by_case.values() for r in rs]
        info = {
            "runs": len(results),
            "pass_rate": sum(r.verdict == "PASS" for r in results) / len(results),
            "critical_runs": sum(bool(critical(r)) for r in results),
            "flaky": sorted(c for c, rs in by_case.items()
                            if len({(r.verdict, tuple(r.failed)) for r in rs}) > 1),
            "regressions": [], "fixes": [], "new_critical": [],
        }
        if version != baseline:
            for case_id, rs in by_case.items():
                before = table[baseline][case_id]
                old = max(RANK[r.verdict] for r in before)
                new = max(RANK[r.verdict] for r in rs)
                if new > old:
                    info["regressions"].append(case_id)
                if new < old:
                    info["fixes"].append(case_id)
                added = set().union(*map(critical, rs)) - set().union(*map(critical, before))
                info["new_critical"] += [f"{case_id}: {c}" for c in sorted(added)]
            gate_failed = gate_failed or bool(info["new_critical"])
        summary[version] = info
    return summary, gate_failed
