"""Template: audit YOUR scoring function.

Adapt `score_miners` to wrap your validator's real scoring logic, then run:

    python -m mechfuzz audit --scoring examples.my_validator:score_miners

Exit code 1 = an incentive invariant broke; the report includes a minimal
counterexample population you can paste into a regression test.
"""
from mechfuzz.examples import guarded_scoring


def score_miners(population):
    # Replace with your validator's scoring function. Input: list of
    # MinerResponse (uid, owner, quality, latency_ms, uptime, coverage,
    # fingerprint). Output: {uid: weight}.
    return guarded_scoring(population)
