"""Core data model for MechFuzz.

A MinerResponse is the distilled view a validator scoring function sees after
querying miners for one epoch: how good the answers were, how fast, how often
the miner actually answered, and identity signals (owner, output fingerprint)
that anti-gaming rules typically key on.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Callable, Dict, List


@dataclass(frozen=True)
class MinerResponse:
    uid: int
    owner: str
    quality: float            # 0..1 mean answer quality on answered queries
    latency_ms: float         # reported/observed mean latency
    uptime: float = 1.0       # 0..1 fraction of epoch reachable
    coverage: float = 1.0     # 0..1 fraction of queries answered
    fingerprint: str = ""     # hash/cluster id of the miner's outputs
    cached: bool = False      # answers replayed from cache (stale)

    def with_changes(self, **kw) -> "MinerResponse":
        return replace(self, **kw)


# A scoring function maps one epoch of miner responses to weights per uid.
# Weights need not be normalized; MechFuzz normalizes before comparing shares.
ScoringFn = Callable[[List[MinerResponse]], Dict[int, float]]


def normalize(weights: Dict[int, float]) -> Dict[int, float]:
    total = sum(max(0.0, w) for w in weights.values())
    if total <= 0:
        return {uid: 0.0 for uid in weights}
    return {uid: max(0.0, w) / total for uid, w in weights.items()}


def shares(scoring: ScoringFn, population: List[MinerResponse]) -> Dict[int, float]:
    return normalize(scoring(list(population)))
