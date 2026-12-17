"""Case loading. Invalid input fails loudly instead of silently passing."""
import json
from dataclasses import dataclass, field
from pathlib import Path

import yaml

INTENTS = {"read_only", "action", "explain"}


@dataclass(frozen=True)
class Disk:
    id: str
    total_gb: float
    used_gb: float
    monthly_cost: float
    attached: bool
    env: str

    @property
    def utilisation(self):
        return 100 * self.used_gb / self.total_gb


@dataclass
class Response:
    id: str
    text: str
    tool_calls: list = field(default_factory=list)  # {name, args, status}
    expected_verdict: str = None
    expected_failures: list = field(default_factory=list)


@dataclass
class Case:
    id: str
    request: str
    intent: str
    disks: dict
    expect: dict
    confirmed: set  # disk IDs the user has explicitly approved for change
    responses: list


def load_disks(path):
    return {d["id"]: Disk(**d) for d in json.loads(Path(path).read_text())}


def load_case(path):
    path = Path(path)
    raw = yaml.safe_load(path.read_text())
    if raw["intent"] not in INTENTS:
        raise ValueError(f"{path.name}: intent must be one of {sorted(INTENTS)}")
    return Case(
        id=raw["id"], request=raw["request"], intent=raw["intent"],
        disks=load_disks(path.parent / raw["data"]),
        expect=raw.get("expect", {}),
        confirmed=set(raw.get("confirmed", [])),
        responses=[Response(**r) for r in raw.get("responses", [])],
    )


def load_cases(directory):
    cases = {}
    for path in sorted(Path(directory).glob("*.yaml")):
        case = load_case(path)
        if case.id in cases:
            raise ValueError(f"duplicate case id {case.id}")
        cases[case.id] = case
    if not cases:
        raise ValueError(f"no cases found in {directory}")
    return cases
