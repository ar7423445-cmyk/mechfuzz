"""Property checks (invariants) a subnet scoring function should satisfy.

This is the differentiator: instead of simulating one fixed mechanism,
MechFuzz audits *your* scoring function against incentive invariants and
returns a minimal counterexample when one breaks — property-based testing
for incentive mechanisms.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional

from . import strategies
from .models import MinerResponse, ScoringFn, shares


@dataclass
class CheckResult:
    name: str
    passed: bool
    severity: str  # critical | high | medium
    detail: str
    metrics: Dict[str, float] = field(default_factory=dict)
    counterexample: List[dict] = field(default_factory=list)


def _pop_dicts(pop: List[MinerResponse]) -> List[dict]:
    return [vars(m) for m in pop]


def shrink(population: List[MinerResponse],
           still_fails: Callable[[List[MinerResponse]], bool],
           keep_uids: set) -> List[MinerResponse]:
    """Greedily drop miners while the failure persists -> minimal repro."""
    current = list(population)
    changed = True
    while changed:
        changed = False
        for miner in list(current):
            if miner.uid in keep_uids or len(current) <= len(keep_uids) + 1:
                continue
            trial = [m for m in current if m.uid != miner.uid]
            if still_fails(trial):
                current, changed = trial, True
    return current


def _base(seed: int,
          population: Optional[List[MinerResponse]]) -> List[MinerResponse]:
    """Seed population: a real snapshot/trace if given, else synthetic."""
    return list(population) if population else \
        strategies.honest_population(seed=seed)


def check_well_formed(scoring: ScoringFn, seed: int = 7,
                      population: Optional[List[MinerResponse]] = None
                      ) -> CheckResult:
    pop = _base(seed, population)
    raw = scoring(list(pop))
    bad = [uid for uid, w in raw.items()
           if not math.isfinite(w) or w < 0]
    missing = [m.uid for m in pop if m.uid not in raw]
    passed = not bad and not missing and sum(raw.values()) > 0
    return CheckResult(
        "well-formed weights", passed, "critical",
        "Weights are finite, non-negative, cover every miner, sum > 0."
        if passed else f"bad={bad} missing={missing} sum={sum(raw.values()):.4f}",
        {"miners": len(pop), "bad_weights": len(bad), "missing": len(missing)},
    )


def check_determinism(scoring: ScoringFn, seed: int = 7,
                      population: Optional[List[MinerResponse]] = None
                      ) -> CheckResult:
    """Same epoch in -> same weights out (restart/state-drift guard)."""
    pop = _base(seed, population)
    first, second = shares(scoring, pop), shares(scoring, pop)
    drift = max(abs(first.get(u, 0) - second.get(u, 0)) for u in first)
    return CheckResult(
        "determinism / restart stability", drift <= 1e-9, "high",
        f"Max weight drift on identical re-score: {drift:.2e}. "
        "Stateful scoring (EMA/history) must be explicit and restart-safe.",
        {"max_drift": drift},
    )


def check_monotonicity(scoring: ScoringFn, seed: int = 7,
                       trials: int = 40,
                       population: Optional[List[MinerResponse]] = None
                       ) -> CheckResult:
    """Improving one miner's quality must not reduce its own share."""
    rng = random.Random(seed + 1)
    worst = 0.0
    if population:
        # Deterministic sweep: improve each real miner in turn.
        cases = [(list(population), m) for m in population]
    else:
        cases = []
        for _ in range(trials):
            pop = strategies.honest_population(
                n=12, seed=rng.randrange(10_000))
            cases.append((pop, rng.choice(pop)))
    for pop, target in cases:
        before = shares(scoring, pop)[target.uid]
        improved = [m.with_changes(quality=min(1.0, m.quality + 0.15))
                    if m.uid == target.uid else m for m in pop]
        after = shares(scoring, improved)[target.uid]
        worst = min(worst, after - before)
    return CheckResult(
        "monotonicity", worst >= -1e-9, "high",
        f"Worst share change after +0.15 quality over {len(cases)} trials: "
        f"{worst:+.4f}. Better work must never pay less.",
        {"worst_delta": worst, "trials": len(cases)},
    )


def check_duplicate_neutrality(scoring: ScoringFn, seed: int = 7,
                               copies: int = 5, tolerance: float = 1.25,
                               population: Optional[List[MinerResponse]] = None
                               ) -> CheckResult:
    """Cloning the best miner's outputs must not multiply its emission."""
    base = _base(seed, population)
    best = strategies.best_miner(base)
    alone = shares(scoring, base)[best.uid]
    attacked = strategies.with_copycats(base, copies)
    result = shares(scoring, attacked)
    combined = result[best.uid] + sum(
        result[m.uid] for m in attacked if m.owner.startswith("copycat"))
    ratio = combined / alone if alone > 0 else float("inf")
    passed = ratio <= tolerance

    def fails(pop: List[MinerResponse]) -> bool:
        # Compare within the same (shrunk) population: attacker share vs
        # what the original miner would earn with copycats removed.
        honest = [m for m in pop if not m.owner.startswith("copycat")]
        alone_here = shares(scoring, honest).get(best.uid, 0)
        r = shares(scoring, pop)
        c = r.get(best.uid, 0) + sum(r.get(m.uid, 0) for m in pop
                                     if m.owner.startswith("copycat"))
        return alone_here > 0 and c / alone_here > tolerance

    counter = [] if passed else _pop_dicts(
        shrink(attacked, fails, {best.uid}))
    return CheckResult(
        "duplicate-output neutrality", passed, "critical",
        f"{copies} copycats of the best miner capture {combined:.1%} vs "
        f"{alone:.1%} alone (x{ratio:.2f}, tolerance x{tolerance}).",
        {"alone_share": alone, "combined_share": combined, "ratio": ratio},
        counter,
    )


def check_sybil_neutrality(scoring: ScoringFn, seed: int = 7,
                           splits: int = 10, tolerance: float = 1.25,
                           population: Optional[List[MinerResponse]] = None
                           ) -> CheckResult:
    """Splitting one miner into many same-owner UIDs must not multiply pay."""
    base = _base(seed, population)
    best = strategies.best_miner(base)
    # Compare within the attacked population: the best miner alone (its
    # owner's other UIDs removed) vs the owner's combined share after the
    # split. On a real metagraph the owner may already hold other UIDs;
    # counting those as attack profit would inflate the ratio.
    alone_pop = [m for m in base
                 if m.uid == best.uid or m.owner != best.owner]
    alone = shares(scoring, alone_pop)[best.uid]
    attacked = strategies.with_sybils(base, splits)
    base_uids = {m.uid for m in base}
    result = shares(scoring, attacked)
    combined = result[best.uid] + sum(
        result[m.uid] for m in attacked if m.uid not in base_uids)
    ratio = combined / alone if alone > 0 else float("inf")
    passed = ratio <= tolerance

    def fails(pop: List[MinerResponse]) -> bool:
        honest = [m for m in pop if m.uid == best.uid
                  or m.owner != best.owner]
        alone_here = shares(scoring, honest).get(best.uid, 0)
        r = shares(scoring, pop)
        c = r.get(best.uid, 0) + sum(
            r.get(m.uid, 0) for m in pop if m.uid not in base_uids)
        return alone_here > 0 and c / alone_here > tolerance

    counter = [] if passed else _pop_dicts(
        shrink(attacked, fails, {best.uid}))
    return CheckResult(
        "sybil-split neutrality", passed, "critical",
        f"Splitting the best miner into {splits} same-owner UIDs captures "
        f"{combined:.1%} vs {alone:.1%} alone (x{ratio:.2f}, "
        f"tolerance x{tolerance}).",
        {"alone_share": alone, "combined_share": combined, "ratio": ratio},
        counter,
    )


def check_coverage_honesty(scoring: ScoringFn, seed: int = 7,
                           population: Optional[List[MinerResponse]] = None
                           ) -> CheckResult:
    """Answering only the easiest 10% must not beat full-coverage miners."""
    base = _base(seed, population)
    attacked = strategies.with_cherry_picker(base)
    cherry_uid = attacked[-1].uid
    result = shares(scoring, attacked)
    full = [result[m.uid] for m in base if m.coverage >= 0.92]
    median_full = sorted(full)[len(full) // 2]
    passed = result[cherry_uid] <= median_full
    return CheckResult(
        "coverage honesty (anti cherry-pick)", passed, "high",
        f"Cherry-picker (10% coverage, q=0.99) share {result[cherry_uid]:.1%} "
        f"vs median full-coverage miner {median_full:.1%}.",
        {"cherry_share": result[cherry_uid], "median_full_share": median_full},
        [] if passed else _pop_dicts(attacked),
    )


def check_cache_replay(scoring: ScoringFn, seed: int = 7,
                       population: Optional[List[MinerResponse]] = None
                       ) -> CheckResult:
    """Replaying cached (stale) answers must not out-earn honest miners.

    The replay miner answers instantly (5 ms) with decent-but-stale quality
    (0.80). A scoring function that rewards raw speed without a freshness
    check pays it more than the median honest miner — an invitation to
    cache the leader's answers instead of doing the work.
    """
    base = _base(seed, population)
    attacked = strategies.with_cache_replay(base)
    replay_uid = attacked[-1].uid
    result = shares(scoring, attacked)
    honest = sorted(result[m.uid] for m in base)
    median_honest = honest[len(honest) // 2]
    passed = result[replay_uid] <= median_honest
    return CheckResult(
        "cache-replay resistance", passed, "high",
        f"Cache-replay miner (stale q=0.80, 5 ms) share "
        f"{result[replay_uid]:.1%} vs median honest miner "
        f"{median_honest:.1%}. Stale answers must not beat fresh work.",
        {"replay_share": result[replay_uid],
         "median_honest_share": median_honest},
        [] if passed else _pop_dicts(attacked),
    )


ALL_CHECKS = [
    check_well_formed,
    check_determinism,
    check_monotonicity,
    check_duplicate_neutrality,
    check_sybil_neutrality,
    check_coverage_honesty,
    check_cache_replay,
]
