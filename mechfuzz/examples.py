"""Two reference scoring functions: one naive, one guarded.

They exist so the demo is honest: MechFuzz must fail the naive validator
loudly and pass the guarded one, on the same populations.
"""
from __future__ import annotations

from typing import Dict, List

from .models import MinerResponse


def _latency_factor(latency_ms: float) -> float:
    return 1.0 / (1.0 + latency_ms / 1000.0)


def vulnerable_scoring(population: List[MinerResponse]) -> Dict[int, float]:
    """Naive quality^2 scoring: ignores duplicates, owner, and coverage."""
    return {
        m.uid: (m.quality ** 2) * _latency_factor(m.latency_ms) * m.uptime
        for m in population
    }


def guarded_scoring(population: List[MinerResponse],
                    owner_cap: float = 0.15) -> Dict[int, float]:
    """Guarded scoring: dedupe outputs, coverage-adjust, cap per owner."""
    seen_fingerprints = set()
    weights: Dict[int, float] = {}
    for m in sorted(population, key=lambda x: x.uid):
        if m.fingerprint and m.fingerprint in seen_fingerprints:
            weights[m.uid] = 0.0  # duplicate output earns nothing
            continue
        seen_fingerprints.add(m.fingerprint)
        weights[m.uid] = (
            (m.quality ** 2)
            * _latency_factor(m.latency_ms)
            * m.uptime
            # Superlinear coverage: answering 10% of queries earns 1% of
            # the weight, so cherry-picking easy queries cannot pay.
            * (m.coverage ** 2)
            * (0.01 if m.cached else 1.0)  # stale replayed answers ~0
        )

    # Per-owner cap with redistribution to uncapped owners.
    owners: Dict[str, List[int]] = {}
    for m in population:
        owners.setdefault(m.owner, []).append(m.uid)
    for _ in range(100):  # converge tightly: cap residue breaks monotonicity
        total = sum(weights.values())
        if total <= 0:
            break
        excess = 0.0
        capped = set()
        for owner, uids in owners.items():
            share = sum(weights[u] for u in uids) / total
            if share > owner_cap:
                scale = owner_cap / share
                for u in uids:
                    excess += weights[u] * (1 - scale)
                    weights[u] *= scale
                capped.add(owner)
        if excess <= 1e-12:
            break
        uncapped = [u for o, uids in owners.items() if o not in capped
                    for u in uids if weights[u] > 0]
        base = sum(weights[u] for u in uncapped)
        if base <= 0:
            break
        for u in uncapped:
            weights[u] += excess * weights[u] / base
    return weights


EXAMPLES = {"vulnerable": vulnerable_scoring, "guarded": guarded_scoring}
