"""Audit runner: run every invariant, summarize, gate CI."""
from __future__ import annotations

from dataclasses import dataclass
from typing import List

from .invariants import ALL_CHECKS, CheckResult
from .models import ScoringFn


@dataclass
class AuditReport:
    target: str
    seed: int
    results: List[CheckResult]

    @property
    def passed(self) -> bool:
        return all(r.passed for r in self.results)

    @property
    def failures(self) -> List[CheckResult]:
        return [r for r in self.results if not r.passed]

    def verdict(self) -> str:
        if self.passed:
            return "MECHANISM HOLDS"
        crit = [r for r in self.failures if r.severity == "critical"]
        return ("MECHANISM GAMEABLE (critical)" if crit
                else "MECHANISM GAMEABLE")


def audit(scoring: ScoringFn, target: str = "scoring-function",
          seed: int = 7) -> AuditReport:
    return AuditReport(target=target, seed=seed,
                       results=[check(scoring, seed=seed)
                                for check in ALL_CHECKS])
