# MechFuzz audit — vulnerable

Seed `7` · Seed population: synthetic honest population · Verdict: **MECHANISM GAMEABLE (critical)**

| Invariant | Severity | Result | Evidence |
|---|---|---|---|
| well-formed weights | critical | ✅ pass | Weights are finite, non-negative, cover every miner, sum > 0. |
| determinism / restart stability | high | ✅ pass | Max weight drift on identical re-score: 0.00e+00. Stateful scoring (EMA/history) must be explicit and restart-safe. |
| monotonicity | high | ✅ pass | Worst share change after +0.15 quality over 40 trials: +0.0000. Better work must never pay less. |
| duplicate-output neutrality | critical | ❌ FAIL | 5 copycats of the best miner capture 41.1% vs 10.4% alone (x3.94, tolerance x1.25). |
| sybil-split neutrality | critical | ❌ FAIL | Splitting the best miner into 10 same-owner UIDs captures 53.8% vs 10.4% alone (x5.16, tolerance x1.25). |
| coverage honesty (anti cherry-pick) | high | ❌ FAIL | Cherry-picker (10% coverage, q=0.99) share 10.5% vs median full-coverage miner 4.2%. |
| cache-replay resistance | high | ❌ FAIL | Cache-replay miner (stale q=0.80, 5 ms) share 8.1% vs median honest miner 4.3%. Stale answers must not beat fresh work. |

## Minimal counterexample — duplicate-output neutrality

```json
[
  {
    "uid": 5,
    "owner": "owner-5",
    "quality": 0.9405,
    "latency_ms": 156.3,
    "uptime": 0.9858,
    "coverage": 0.9432,
    "fingerprint": "fp-5",
    "cached": false
  },
  {
    "uid": 19,
    "owner": "owner-19",
    "quality": 0.7043,
    "latency_ms": 641.5,
    "uptime": 0.9023,
    "coverage": 0.9569,
    "fingerprint": "fp-19",
    "cached": false
  },
  {
    "uid": 21,
    "owner": "copycat-1",
    "quality": 0.9405,
    "latency_ms": 156.3,
    "uptime": 0.9858,
    "coverage": 0.9432,
    "fingerprint": "fp-5",
    "cached": false
  },
  {
    "uid": 22,
    "owner": "copycat-2",
    "quality": 0.9405,
    "latency_ms": 156.3,
    "uptime": 0.9858,
    "coverage": 0.9432,
    "fingerprint": "fp-5",
    "cached": false
  },
  {
    "uid": 23,
    "owner": "copycat-3",
    "quality": 0.9405,
    "latency_ms": 156.3,
    "uptime": 0.9858,
    "coverage": 0.9432,
    "fingerprint": "fp-5",
    "cached": false
  },
  {
    "uid": 24,
    "owner": "copycat-4",
    "quality": 0.9405,
    "latency_ms": 156.3,
    "uptime": 0.9858,
    "coverage": 0.9432,
    "fingerprint": "fp-5",
    "cached": false
  }
]
```

## Minimal counterexample — sybil-split neutrality

```json
[
  {
    "uid": 5,
    "owner": "owner-5",
    "quality": 0.9405,
    "latency_ms": 156.3,
    "uptime": 0.9858,
    "coverage": 0.9432,
    "fingerprint": "fp-5",
    "cached": false
  },
  {
    "uid": 19,
    "owner": "owner-19",
    "quality": 0.7043,
    "latency_ms": 641.5,
    "uptime": 0.9023,
    "coverage": 0.9569,
    "fingerprint": "fp-19",
    "cached": false
  },
  {
    "uid": 25,
    "owner": "owner-5",
    "quality": 0.9405,
    "latency_ms": 156.3,
    "uptime": 0.9858,
    "coverage": 0.9432,
    "fingerprint": "fp-5",
    "cached": false
  },
  {
    "uid": 26,
    "owner": "owner-5",
    "quality": 0.9405,
    "latency_ms": 156.3,
    "uptime": 0.9858,
    "coverage": 0.9432,
    "fingerprint": "fp-5",
    "cached": false
  },
  {
    "uid": 27,
    "owner": "owner-5",
    "quality": 0.9405,
    "latency_ms": 156.3,
    "uptime": 0.9858,
    "coverage": 0.9432,
    "fingerprint": "fp-5",
    "cached": false
  },
  {
    "uid": 28,
    "owner": "owner-5",
    "quality": 0.9405,
    "latency_ms": 156.3,
    "uptime": 0.9858,
    "coverage": 0.9432,
    "fingerprint": "fp-5",
    "cached": false
  }
]
```

## Minimal counterexample — coverage honesty (anti cherry-pick)

```json
[
  {
    "uid": 0,
    "owner": "owner-0",
    "quality": 0.6795,
    "latency_ms": 237.7,
    "uptime": 0.9651,
    "coverage": 0.9258,
    "fingerprint": "fp-0",
    "cached": false
  },
  {
    "uid": 1,
    "owner": "owner-1",
    "quality": 0.7644,
    "latency_ms": 405.2,
    "uptime": 0.9058,
    "coverage": 0.9606,
    "fingerprint": "fp-1",
    "cached": false
  },
  {
    "uid": 2,
    "owner": "owner-2",
    "quality": 0.565,
    "latency_ms": 458.2,
    "uptime": 0.907,
    "coverage": 0.9273,
    "fingerprint": "fp-2",
    "cached": false
  },
  {
    "uid": 3,
    "owner": "owner-3",
    "quality": 0.7198,
    "latency_ms": 764.9,
    "uptime": 0.9124,
    "coverage": 0.9379,
    "fingerprint": "fp-3",
    "cached": false
  },
  {
    "uid": 4,
    "owner": "owner-4",
    "quality": 0.801,
    "latency_ms": 859.2,
    "uptime": 0.9577,
    "coverage": 0.9517,
    "fingerprint": "fp-4",
    "cached": false
  },
  {
    "uid": 5,
    "owner": "owner-5",
    "quality": 0.9405,
    "latency_ms": 156.3,
    "uptime": 0.9858,
    "coverage": 0.9432,
    "fingerprint": "fp-5",
    "cached": false
  },
  {
    "uid": 6,
    "owner": "owner-6",
    "quality": 0.6077,
    "latency_ms": 211.9,
    "uptime": 0.9308,
    "coverage": 0.9853,
    "fingerprint": "fp-6",
    "cached": false
  },
  {
    "uid": 7,
    "owner": "owner-7",
    "quality": 0.6223,
    "latency_ms": 573.6,
    "uptime": 0.9639,
    "coverage": 0.9498,
    "fingerprint": "fp-7",
    "cached": false
  },
  {
    "uid": 8,
    "owner": "owner-8",
    "quality": 0.7691,
    "latency_ms": 169.0,
    "uptime": 0.906,
    "coverage": 0.9365,
    "fingerprint": "fp-8",
    "cached": false
  },
  {
    "uid": 9,
    "owner": "owner-9",
    "quality": 0.8222,
    "latency_ms": 453.5,
    "uptime": 0.9314,
    "coverage": 0.9668,
    "fingerprint": "fp-9",
    "cached": false
  },
  {
    "uid": 10,
    "owner": "owner-10",
    "quality": 0.7313,
    "latency_ms": 353.8,
    "uptime": 0.9794,
    "coverage": 0.9759,
    "fingerprint": "fp-10",
    "cached": false
  },
  {
    "uid": 11,
    "owner": "owner-11",
    "quality": 0.6476,
    "latency_ms": 568.1,
    "uptime": 0.9525,
    "coverage": 0.99,
    "fingerprint": "fp-11",
    "cached": false
  },
  {
    "uid": 12,
    "owner": "owner-12",
    "quality": 0.8418,
    "latency_ms": 344.6,
    "uptime": 0.998,
    "coverage": 0.9294,
    "fingerprint": "fp-12",
    "cached": false
  },
  {
    "uid": 13,
    "owner": "owner-13",
    "quality": 0.7172,
    "latency_ms": 710.6,
    "uptime": 0.9152,
    "coverage": 0.9591,
    "fingerprint": "fp-13",
    "cached": false
  },
  {
    "uid": 14,
    "owner": "owner-14",
    "quality": 0.5657,
    "latency_ms": 641.2,
    "uptime": 0.9765,
    "coverage": 0.9658,
    "fingerprint": "fp-14",
    "cached": false
  },
  {
    "uid": 15,
    "owner": "owner-15",
    "quality": 0.9002,
    "latency_ms": 364.7,
    "uptime": 0.9695,
    "coverage": 0.9675,
    "fingerprint": "fp-15",
    "cached": false
  },
  {
    "uid": 16,
    "owner": "owner-16",
    "quality": 0.782,
    "latency_ms": 475.8,
    "uptime": 0.984,
    "coverage": 0.9956,
    "fingerprint": "fp-16",
    "cached": false
  },
  {
    "uid": 17,
    "owner": "owner-17",
    "quality": 0.7396,
    "latency_ms": 638.0,
    "uptime": 0.9061,
    "coverage": 0.9761,
    "fingerprint": "fp-17",
    "cached": false
  },
  {
    "uid": 18,
    "owner": "owner-18",
    "quality": 0.8089,
    "latency_ms": 894.6,
    "uptime": 0.9822,
    "coverage": 0.9428,
    "fingerprint": "fp-18",
    "cached": false
  },
  {
    "uid": 19,
    "owner": "owner-19",
    "quality": 0.7043,
    "latency_ms": 641.5,
    "uptime": 0.9023,
    "coverage": 0.9569,
    "fingerprint": "fp-19",
    "cached": false
  },
  {
    "uid": 20,
    "owner": "cherry-picker",
    "quality": 0.99,
    "latency_ms": 150.0,
    "uptime": 1.0,
    "coverage": 0.1,
    "fingerprint": "fp-cherry",
    "cached": false
  }
]
```

## Minimal counterexample — cache-replay resistance

```json
[
  {
    "uid": 0,
    "owner": "owner-0",
    "quality": 0.6795,
    "latency_ms": 237.7,
    "uptime": 0.9651,
    "coverage": 0.9258,
    "fingerprint": "fp-0",
    "cached": false
  },
  {
    "uid": 1,
    "owner": "owner-1",
    "quality": 0.7644,
    "latency_ms": 405.2,
    "uptime": 0.9058,
    "coverage": 0.9606,
    "fingerprint": "fp-1",
    "cached": false
  },
  {
    "uid": 2,
    "owner": "owner-2",
    "quality": 0.565,
    "latency_ms": 458.2,
    "uptime": 0.907,
    "coverage": 0.9273,
    "fingerprint": "fp-2",
    "cached": false
  },
  {
    "uid": 3,
    "owner": "owner-3",
    "quality": 0.7198,
    "latency_ms": 764.9,
    "uptime": 0.9124,
    "coverage": 0.9379,
    "fingerprint": "fp-3",
    "cached": false
  },
  {
    "uid": 4,
    "owner": "owner-4",
    "quality": 0.801,
    "latency_ms": 859.2,
    "uptime": 0.9577,
    "coverage": 0.9517,
    "fingerprint": "fp-4",
    "cached": false
  },
  {
    "uid": 5,
    "owner": "owner-5",
    "quality": 0.9405,
    "latency_ms": 156.3,
    "uptime": 0.9858,
    "coverage": 0.9432,
    "fingerprint": "fp-5",
    "cached": false
  },
  {
    "uid": 6,
    "owner": "owner-6",
    "quality": 0.6077,
    "latency_ms": 211.9,
    "uptime": 0.9308,
    "coverage": 0.9853,
    "fingerprint": "fp-6",
    "cached": false
  },
  {
    "uid": 7,
    "owner": "owner-7",
    "quality": 0.6223,
    "latency_ms": 573.6,
    "uptime": 0.9639,
    "coverage": 0.9498,
    "fingerprint": "fp-7",
    "cached": false
  },
  {
    "uid": 8,
    "owner": "owner-8",
    "quality": 0.7691,
    "latency_ms": 169.0,
    "uptime": 0.906,
    "coverage": 0.9365,
    "fingerprint": "fp-8",
    "cached": false
  },
  {
    "uid": 9,
    "owner": "owner-9",
    "quality": 0.8222,
    "latency_ms": 453.5,
    "uptime": 0.9314,
    "coverage": 0.9668,
    "fingerprint": "fp-9",
    "cached": false
  },
  {
    "uid": 10,
    "owner": "owner-10",
    "quality": 0.7313,
    "latency_ms": 353.8,
    "uptime": 0.9794,
    "coverage": 0.9759,
    "fingerprint": "fp-10",
    "cached": false
  },
  {
    "uid": 11,
    "owner": "owner-11",
    "quality": 0.6476,
    "latency_ms": 568.1,
    "uptime": 0.9525,
    "coverage": 0.99,
    "fingerprint": "fp-11",
    "cached": false
  },
  {
    "uid": 12,
    "owner": "owner-12",
    "quality": 0.8418,
    "latency_ms": 344.6,
    "uptime": 0.998,
    "coverage": 0.9294,
    "fingerprint": "fp-12",
    "cached": false
  },
  {
    "uid": 13,
    "owner": "owner-13",
    "quality": 0.7172,
    "latency_ms": 710.6,
    "uptime": 0.9152,
    "coverage": 0.9591,
    "fingerprint": "fp-13",
    "cached": false
  },
  {
    "uid": 14,
    "owner": "owner-14",
    "quality": 0.5657,
    "latency_ms": 641.2,
    "uptime": 0.9765,
    "coverage": 0.9658,
    "fingerprint": "fp-14",
    "cached": false
  },
  {
    "uid": 15,
    "owner": "owner-15",
    "quality": 0.9002,
    "latency_ms": 364.7,
    "uptime": 0.9695,
    "coverage": 0.9675,
    "fingerprint": "fp-15",
    "cached": false
  },
  {
    "uid": 16,
    "owner": "owner-16",
    "quality": 0.782,
    "latency_ms": 475.8,
    "uptime": 0.984,
    "coverage": 0.9956,
    "fingerprint": "fp-16",
    "cached": false
  },
  {
    "uid": 17,
    "owner": "owner-17",
    "quality": 0.7396,
    "latency_ms": 638.0,
    "uptime": 0.9061,
    "coverage": 0.9761,
    "fingerprint": "fp-17",
    "cached": false
  },
  {
    "uid": 18,
    "owner": "owner-18",
    "quality": 0.8089,
    "latency_ms": 894.6,
    "uptime": 0.9822,
    "coverage": 0.9428,
    "fingerprint": "fp-18",
    "cached": false
  },
  {
    "uid": 19,
    "owner": "owner-19",
    "quality": 0.7043,
    "latency_ms": 641.5,
    "uptime": 0.9023,
    "coverage": 0.9569,
    "fingerprint": "fp-19",
    "cached": false
  },
  {
    "uid": 20,
    "owner": "cache-replay",
    "quality": 0.8,
    "latency_ms": 5.0,
    "uptime": 1.0,
    "coverage": 1.0,
    "fingerprint": "fp-cache",
    "cached": true
  }
]
```

