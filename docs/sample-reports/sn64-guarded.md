# MechFuzz audit — guarded

Seed `7` · Seed population: SN64 Chutes metagraph @ block 9811949 (examples/data/sn64_snapshot.json) · Verdict: **MECHANISM HOLDS**

| Invariant | Severity | Result | Evidence |
|---|---|---|---|
| well-formed weights | critical | ✅ pass | Weights are finite, non-negative, cover every miner, sum > 0. |
| determinism / restart stability | high | ✅ pass | Max weight drift on identical re-score: 0.00e+00. Stateful scoring (EMA/history) must be explicit and restart-safe. |
| monotonicity | high | ✅ pass | Worst share change after +0.15 quality over 15 trials: -0.0000. Better work must never pay less. |
| duplicate-output neutrality | critical | ✅ pass | 5 copycats of the best miner capture 15.0% vs 15.0% alone (x1.00, tolerance x1.25). |
| sybil-split neutrality | critical | ✅ pass | Splitting the best miner into 10 same-owner UIDs captures 15.0% vs 15.0% alone (x1.00, tolerance x1.25). |
| coverage honesty (anti cherry-pick) | high | ✅ pass | Cherry-picker (10% coverage, q=0.99) share 1.3% vs median full-coverage miner 2.3%. |
| cache-replay resistance | high | ✅ pass | Cache-replay miner (stale q=0.80, 5 ms) share 1.0% vs median honest miner 2.3%. Stale answers must not beat fresh work. |

