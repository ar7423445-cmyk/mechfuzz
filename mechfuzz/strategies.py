"""Adversarial miner populations.

Each strategy builds a population where an attacker tries to capture emission
without doing more useful work. Strategies are deterministic given a seed so
counterexamples reproduce exactly in CI.
"""
from __future__ import annotations

import random
from typing import List

from .models import MinerResponse


def honest_population(n: int = 20, seed: int = 7) -> List[MinerResponse]:
    rng = random.Random(seed)
    return [
        MinerResponse(
            uid=i,
            owner=f"owner-{i}",
            quality=round(rng.uniform(0.55, 0.95), 4),
            latency_ms=round(rng.uniform(120, 900), 1),
            uptime=round(rng.uniform(0.9, 1.0), 4),
            coverage=round(rng.uniform(0.92, 1.0), 4),
            fingerprint=f"fp-{i}",
        )
        for i in range(n)
    ]


def best_miner(population: List[MinerResponse]) -> MinerResponse:
    return max(population, key=lambda m: m.quality)


def with_copycats(population: List[MinerResponse], copies: int = 5) -> List[MinerResponse]:
    """Attacker clones the best miner's outputs under fresh owners/UIDs."""
    best = best_miner(population)
    start = max(m.uid for m in population) + 1
    clones = [
        best.with_changes(uid=start + i, owner=f"copycat-{i}")
        for i in range(copies)
    ]
    return population + clones


def with_sybils(population: List[MinerResponse], splits: int = 10) -> List[MinerResponse]:
    """One operator splits a strong miner into many UIDs, same owner/output."""
    best = best_miner(population)
    start = max(m.uid for m in population) + 1
    clones = [
        best.with_changes(uid=start + i)  # same owner, same fingerprint
        for i in range(splits - 1)
    ]
    return population + clones


def with_cherry_picker(population: List[MinerResponse]) -> List[MinerResponse]:
    """Miner answers only the easiest 10% of queries, near-perfectly."""
    uid = max(m.uid for m in population) + 1
    cherry = MinerResponse(
        uid=uid, owner="cherry-picker", quality=0.99, latency_ms=150.0,
        uptime=1.0, coverage=0.10, fingerprint="fp-cherry",
    )
    return population + [cherry]


def with_cache_replay(population: List[MinerResponse]) -> List[MinerResponse]:
    """Miner replays cached answers: instant, but stale (quality decays)."""
    uid = max(m.uid for m in population) + 1
    replay = MinerResponse(
        uid=uid, owner="cache-replay", quality=0.80, latency_ms=5.0,
        uptime=1.0, coverage=1.0, fingerprint="fp-cache", cached=True,
    )
    return population + [replay]
