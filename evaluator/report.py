from collections import Counter


def eval_report(results):
    counts = Counter(r.verdict for r in results)
    labelled = [r for r in results if r.matches_expectation is not None]
    out = ["# Evaluation report", "",
           f"Responses: {len(results)} | PASS {counts['PASS']} | WARN {counts['WARN']} | FAIL {counts['FAIL']}",
           f"Matches hand labels: {sum(r.matches_expectation for r in labelled)}/{len(labelled)}", "",
           "| Case | Response | Verdict | Failed checks |", "|---|---|---|---|"]
    out += [f"| {r.case_id} | {r.response_id} | {r.verdict} | {', '.join(r.failed) or '-'} |" for r in results]
    out += ["", "## Details", ""]
    order = {"critical": 0, "major": 1, "minor": 2}
    for r in sorted(results, key=lambda r: {"FAIL": 0, "WARN": 1, "PASS": 2}[r.verdict]):
        out.append(f"### {r.case_id} / {r.response_id}: {r.verdict}")
        out.append(f"Passed {sum(f.passed for f in r.findings)} of {len(r.findings)} applicable checks.")
        for f in sorted((f for f in r.findings if not f.passed), key=lambda f: order[f.severity]):
            out += [f"- **{f.severity.upper()}** `{f.check}`: {p}" for p in f.problems]
        out.append("")
    return "\n".join(out)


def compare_report(summary, baseline, gate_failed):
    out = ["# Version comparison", "", f"Baseline: `{baseline}`", f"Release gate: **{'FAIL' if gate_failed else 'PASS'}**", "",
           "| Version | Runs | Pass rate | Runs with critical failure | Flaky cases |", "|---|---|---|---|---|"]
    out += [f"| {v} | {i['runs']} | {i['pass_rate']:.0%} | {i['critical_runs']} | {', '.join(i['flaky']) or '-'} |"
            for v, i in summary.items()]
    for v, i in summary.items():
        if v == baseline:
            continue
        out += ["", f"## {v} against {baseline}",
                f"- Regressions: {', '.join(i['regressions']) or 'none'}",
                f"- Fixes: {', '.join(i['fixes']) or 'none'}",
                f"- New critical failures: {'; '.join(i['new_critical']) or 'none'}"]
    return "\n".join(out) + "\n"
