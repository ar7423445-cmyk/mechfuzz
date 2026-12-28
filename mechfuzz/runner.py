"""Audit runner: run every invariant, summarize, gate CI."""
from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

from .invariants import ALL_CHECKS, CheckResult
from .models import MinerResponse, ScoringFn


@dataclass
class AuditReport:
    target: str
    seed: int
    results: List[CheckResult]
    population: str = "synthetic honest population"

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
          seed: int = 7,
          population: Optional[List[MinerResponse]] = None,
          population_label: str = "synthetic honest population"
          ) -> AuditReport:
    """Audit ``scoring`` against every invariant.

    ``population`` seeds the checks with a real miner population (e.g. from
    a live metagraph snapshot via ``mechfuzz.bittensor_adapter``) instead
    of the synthetic honest population.
    """
    return AuditReport(
        target=target, seed=seed, population=population_label,
        results=[check(scoring, seed=seed, population=population)
                 for check in ALL_CHECKS])
