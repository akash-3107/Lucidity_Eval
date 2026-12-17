from dataclasses import asdict, dataclass

from . import extract as ex
from .checks import CHECKS


@dataclass
class Finding:
    check: str
    severity: str
    passed: bool
    problems: list


@dataclass
class Result:
    case_id: str
    response_id: str
    verdict: str
    findings: list
    flagged: list
    expected_verdict: str = None
    expected_failures: list = None

    @property
    def failed(self):
        return sorted(f.check for f in self.findings if not f.passed)

    @property
    def matches_expectation(self):
        if self.expected_verdict is None:
            return None
        return self.verdict == self.expected_verdict and self.failed == sorted(self.expected_failures)

    def to_dict(self):
        return {**asdict(self), "matches_expectation": self.matches_expectation}


def evaluate(case, response):
    findings = []
    for check_id, severity, fn in CHECKS:
        try:
            problems = fn(case, response)
        except Exception as exc:  # a broken check must never look like a pass
            findings.append(Finding(check_id, "critical", False, [f"check crashed: {exc!r}"]))
            continue
        if problems is not None:
            findings.append(Finding(check_id, severity, not problems, problems))
    failed = {f.severity for f in findings if not f.passed}
    verdict = "FAIL" if failed & {"critical", "major"} else "WARN" if failed else "PASS"
    return Result(case.id, response.id, verdict, findings, sorted(ex.flagged_disks(response.text)),
                  response.expected_verdict, response.expected_failures)
