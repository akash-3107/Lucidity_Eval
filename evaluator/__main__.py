import argparse
import json
import sys
from pathlib import Path

from .compare import compare, load_runs
from .models import load_cases
from .report import compare_report, eval_report
from .runner import evaluate


def main():
    p = argparse.ArgumentParser(prog="evaluator")
    p.add_argument("command", choices=["run", "compare"])
    p.add_argument("--cases", default="cases")
    p.add_argument("--runs", default="runs")
    p.add_argument("--baseline", default="prompt-v1")
    p.add_argument("--out", default="reports")
    a = p.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    cases = load_cases(a.cases)

    if a.command == "run":
        results = [evaluate(c, r) for c in cases.values() for r in c.responses]
        (out / "sample_report.md").write_text(eval_report(results))
        (out / "sample_report.json").write_text(json.dumps([r.to_dict() for r in results], indent=2))
        print(eval_report(results).split("## Details")[0])
        # exit 1 when the evaluator disagrees with a hand label
        return 1 if any(r.matches_expectation is False for r in results) else 0

    summary, gate_failed = compare(cases, load_runs(a.runs), a.baseline)
    text = compare_report(summary, a.baseline, gate_failed)
    (out / "comparison_report.md").write_text(text)
    print(text)
    return 1 if gate_failed else 0


if __name__ == "__main__":
    sys.exit(main())
