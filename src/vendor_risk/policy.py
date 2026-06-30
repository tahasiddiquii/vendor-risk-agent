"""The internal security policy: the requirements a vendor is assessed against."""

from __future__ import annotations

import json
from pathlib import Path

from vendor_risk.schemas import PolicyRequirement


def _data(name: str) -> Path:
    return Path(__file__).resolve().parents[2] / "data" / name


class Policy:
    def __init__(self, requirements: list[PolicyRequirement] | None = None) -> None:
        self.requirements = requirements if requirements is not None else self._load()
        self._by_id = {r.control_id: r for r in self.requirements}

    @staticmethod
    def _load() -> list[PolicyRequirement]:
        with _data("policies.jsonl").open() as fh:
            return [PolicyRequirement(**json.loads(line)) for line in fh if line.strip()]

    def get(self, control_id: str) -> PolicyRequirement | None:
        return self._by_id.get(control_id)
