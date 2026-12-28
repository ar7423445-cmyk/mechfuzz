# MechFuzz audit — vulnerable

Seed `7` · Seed population: SN64 Chutes metagraph @ block 9811949 (examples/data/sn64_snapshot.json) · Verdict: **MECHANISM GAMEABLE (critical)**

| Invariant | Severity | Result | Evidence |
|---|---|---|---|
| well-formed weights | critical | ✅ pass | Weights are finite, non-negative, cover every miner, sum > 0. |
| determinism / restart stability | high | ✅ pass | Max weight drift on identical re-score: 0.00e+00. Stateful scoring (EMA/history) must be explicit and restart-safe. |
| monotonicity | high | ✅ pass | Worst share change after +0.15 quality over 15 trials: +0.0000. Better work must never pay less. |
| duplicate-output neutrality | critical | ❌ FAIL | 5 copycats of the best miner capture 77.8% vs 36.9% alone (x2.11, tolerance x1.25). |
| sybil-split neutrality | critical | ❌ FAIL | Splitting the best miner into 10 same-owner UIDs captures 85.4% vs 36.9% alone (x2.31, tolerance x1.25). |
| coverage honesty (anti cherry-pick) | high | ❌ FAIL | Cherry-picker (10% coverage, q=0.99) share 45.0% vs median full-coverage miner 0.8%. |
| cache-replay resistance | high | ❌ FAIL | Cache-replay miner (stale q=0.80, 5 ms) share 37.9% vs median honest miner 0.9%. Stale answers must not beat fresh work. |

## Minimal counterexample — duplicate-output neutrality

```json
[
  {
    "uid": 194,
    "owner": "5FEjCm9dy1k9DKSq2Ui3jW12cQEYihYYDr4M2y8NT3f13p9S",
    "quality": 0.408373,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5FEm1meweWcvYcsWUZi6gto8i1F3GtVGQqzqAtMkvgntBovj",
    "cached": false
  },
  {
    "uid": 207,
    "owner": "5FyBy1yBnm1ZLoLGEskzXWLbsCuC9961fkLG1ZTs9DbcnpMB",
    "quality": 1.0,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5CSa1rZAzh8Nf9nT9wMBghE6DPzTFoEdWZaRXD6mdVBkVJhw",
    "cached": false
  },
  {
    "uid": 254,
    "owner": "5C8WW14SqWCoc468Pdu8tffzSm2bE9encRxT9uSHbVg4adej",
    "quality": 0.534203,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5CXtLcdfx14eBZbZvpqXjPPrknw2rgwwGBnHZcZJr34wJdfu",
    "cached": false
  },
  {
    "uid": 258,
    "owner": "copycat-3",
    "quality": 1.0,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5CSa1rZAzh8Nf9nT9wMBghE6DPzTFoEdWZaRXD6mdVBkVJhw",
    "cached": false
  },
  {
    "uid": 259,
    "owner": "copycat-4",
    "quality": 1.0,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5CSa1rZAzh8Nf9nT9wMBghE6DPzTFoEdWZaRXD6mdVBkVJhw",
    "cached": false
  }
]
```

## Minimal counterexample — sybil-split neutrality

```json
[
  {
    "uid": 207,
    "owner": "5FyBy1yBnm1ZLoLGEskzXWLbsCuC9961fkLG1ZTs9DbcnpMB",
    "quality": 1.0,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5CSa1rZAzh8Nf9nT9wMBghE6DPzTFoEdWZaRXD6mdVBkVJhw",
    "cached": false
  },
  {
    "uid": 228,
    "owner": "5F6ULKWSWEmarSNZad2F9Hj7uAV9VJ5GeMgPXWjmMDGZiQWn",
    "quality": 0.164798,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5FAE5ByHSsV6VKFB8yy2YjG4K3rfUEd17XmktFh4DgG8qufX",
    "cached": false
  },
  {
    "uid": 254,
    "owner": "5C8WW14SqWCoc468Pdu8tffzSm2bE9encRxT9uSHbVg4adej",
    "quality": 0.534203,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5CXtLcdfx14eBZbZvpqXjPPrknw2rgwwGBnHZcZJr34wJdfu",
    "cached": false
  },
  {
    "uid": 258,
    "owner": "5FyBy1yBnm1ZLoLGEskzXWLbsCuC9961fkLG1ZTs9DbcnpMB",
    "quality": 1.0,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5CSa1rZAzh8Nf9nT9wMBghE6DPzTFoEdWZaRXD6mdVBkVJhw",
    "cached": false
  },
  {
    "uid": 259,
    "owner": "5FyBy1yBnm1ZLoLGEskzXWLbsCuC9961fkLG1ZTs9DbcnpMB",
    "quality": 1.0,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5CSa1rZAzh8Nf9nT9wMBghE6DPzTFoEdWZaRXD6mdVBkVJhw",
    "cached": false
  },
  {
    "uid": 260,
    "owner": "5FyBy1yBnm1ZLoLGEskzXWLbsCuC9961fkLG1ZTs9DbcnpMB",
    "quality": 1.0,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5CSa1rZAzh8Nf9nT9wMBghE6DPzTFoEdWZaRXD6mdVBkVJhw",
    "cached": false
  },
  {
    "uid": 261,
    "owner": "5FyBy1yBnm1ZLoLGEskzXWLbsCuC9961fkLG1ZTs9DbcnpMB",
    "quality": 1.0,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5CSa1rZAzh8Nf9nT9wMBghE6DPzTFoEdWZaRXD6mdVBkVJhw",
    "cached": false
  },
  {
    "uid": 262,
    "owner": "5FyBy1yBnm1ZLoLGEskzXWLbsCuC9961fkLG1ZTs9DbcnpMB",
    "quality": 1.0,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5CSa1rZAzh8Nf9nT9wMBghE6DPzTFoEdWZaRXD6mdVBkVJhw",
    "cached": false
  },
  {
    "uid": 263,
    "owner": "5FyBy1yBnm1ZLoLGEskzXWLbsCuC9961fkLG1ZTs9DbcnpMB",
    "quality": 1.0,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5CSa1rZAzh8Nf9nT9wMBghE6DPzTFoEdWZaRXD6mdVBkVJhw",
    "cached": false
  }
]
```

## Minimal counterexample — coverage honesty (anti cherry-pick)

```json
[
  {
    "uid": 8,
    "owner": "5CK1u3qe6ZCHgpcCvGYf2H4acrZBAPam7extoxE6ntk7mymi",
    "quality": 0.197056,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5CUQK1orC4gBwCwV36AtSvHX4ZDJzqF2ibeWmw69usiG277u",
    "cached": false
  },
  {
    "uid": 14,
    "owner": "5FgnL18mnLceSELhjDhRbRRJGJBBhGFT7DKoexopNGqBwdhg",
    "quality": 0.721421,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5CSng9xqwnpdDjMvYM6sSdUkGX599cj5Xo3sqKNpUatgRXkr",
    "cached": false
  },
  {
    "uid": 21,
    "owner": "5DRWsfiAvpyNrxDmZDU5ZiUCcZky3VA4WqqYN7qyAjpPJhma",
    "quality": 0.11012,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5EUtk2S5cVnvayVEP9oya56sJwVENaWvD3FyrmDETdu4ri6a",
    "cached": false
  },
  {
    "uid": 29,
    "owner": "5DZNF8tQc4dPLaLyriNh7f834Ci9C91rsLmPWgyL6cRpbeuP",
    "quality": 0.083047,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5HGZ5W1CaCn8JWbmdX1JA7TMxV139yVmiDCk2uQGgqmFKdSX",
    "cached": false
  },
  {
    "uid": 52,
    "owner": "5DqEWf4WN71Z5Aad8aKL8v8ZUmTikLWvMMvjhobyBHe3A9zm",
    "quality": 0.500496,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5DSNQRRFBsmpw9Ez36rj3816XdTq9b7rsdq27KhmbKKcUtJj",
    "cached": false
  },
  {
    "uid": 73,
    "owner": "5CFYQLfrhm4PQzfdmXGU2YysMVt4p5EARv5bmbuqMsh7L9Mk",
    "quality": 0.442767,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5CcK3MtAA3vX51fK5NY3MafqThMXrbnoX6GCBu1iWGs4imwL",
    "cached": false
  },
  {
    "uid": 82,
    "owner": "5GVui6ZpofmN8QAfT7oEijHLQoz28ZKWmPDtdEVNEu2k6qNe",
    "quality": 0.193472,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5G6wUYjqDJJXUkc5NWT2piydQSBJFuVak9mtCPMUqwByDGzc",
    "cached": false
  },
  {
    "uid": 110,
    "owner": "5Coiog4GttCzH1MN2KWZGbKyFkMkXSfLGCuKtpTBUcXNvxNu",
    "quality": 0.043697,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5Eex5C9wHUGBKfEi6ZzAyXKbXEnqjUydhbF6pLiEahTtV1gC",
    "cached": false
  },
  {
    "uid": 125,
    "owner": "5G9TxMVWn7RjtYjciQKcnG4kRXebTzGvzNksVHh7Bm7GQfMF",
    "quality": 0.11012,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5ECA8dQkwJMd4jKTSZHXS19SRZ8N1wQyiXFbr7o2Dy3Rjmzy",
    "cached": false
  },
  {
    "uid": 127,
    "owner": "5F96CYeDZdkyrwk9socjq83Rn3jsDAcmYeD7nzNwoTESGKtx",
    "quality": 0.112636,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5CLbM842Je1U2hWG78DgVszwM7Cb4C4gSMfuAWqkHVfwyUc5",
    "cached": false
  },
  {
    "uid": 145,
    "owner": "5DUM51MHQs6fAHRfTKBpzrHiReJq9RwNZxrk3HVkS8ebJTHK",
    "quality": 0.375048,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5FEqkBXYvYxWA4yvGBMPuAcXA8Egj44KbtQkyzFRRMe3zir5",
    "cached": false
  },
  {
    "uid": 194,
    "owner": "5FEjCm9dy1k9DKSq2Ui3jW12cQEYihYYDr4M2y8NT3f13p9S",
    "quality": 0.408373,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5FEm1meweWcvYcsWUZi6gto8i1F3GtVGQqzqAtMkvgntBovj",
    "cached": false
  },
  {
    "uid": 207,
    "owner": "5FyBy1yBnm1ZLoLGEskzXWLbsCuC9961fkLG1ZTs9DbcnpMB",
    "quality": 1.0,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5CSa1rZAzh8Nf9nT9wMBghE6DPzTFoEdWZaRXD6mdVBkVJhw",
    "cached": false
  },
  {
    "uid": 228,
    "owner": "5F6ULKWSWEmarSNZad2F9Hj7uAV9VJ5GeMgPXWjmMDGZiQWn",
    "quality": 0.164798,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5FAE5ByHSsV6VKFB8yy2YjG4K3rfUEd17XmktFh4DgG8qufX",
    "cached": false
  },
  {
    "uid": 254,
    "owner": "5C8WW14SqWCoc468Pdu8tffzSm2bE9encRxT9uSHbVg4adej",
    "quality": 0.534203,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5CXtLcdfx14eBZbZvpqXjPPrknw2rgwwGBnHZcZJr34wJdfu",
    "cached": false
  },
  {
    "uid": 255,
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
    "uid": 8,
    "owner": "5CK1u3qe6ZCHgpcCvGYf2H4acrZBAPam7extoxE6ntk7mymi",
    "quality": 0.197056,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5CUQK1orC4gBwCwV36AtSvHX4ZDJzqF2ibeWmw69usiG277u",
    "cached": false
  },
  {
    "uid": 14,
    "owner": "5FgnL18mnLceSELhjDhRbRRJGJBBhGFT7DKoexopNGqBwdhg",
    "quality": 0.721421,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5CSng9xqwnpdDjMvYM6sSdUkGX599cj5Xo3sqKNpUatgRXkr",
    "cached": false
  },
  {
    "uid": 21,
    "owner": "5DRWsfiAvpyNrxDmZDU5ZiUCcZky3VA4WqqYN7qyAjpPJhma",
    "quality": 0.11012,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5EUtk2S5cVnvayVEP9oya56sJwVENaWvD3FyrmDETdu4ri6a",
    "cached": false
  },
  {
    "uid": 29,
    "owner": "5DZNF8tQc4dPLaLyriNh7f834Ci9C91rsLmPWgyL6cRpbeuP",
    "quality": 0.083047,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5HGZ5W1CaCn8JWbmdX1JA7TMxV139yVmiDCk2uQGgqmFKdSX",
    "cached": false
  },
  {
    "uid": 52,
    "owner": "5DqEWf4WN71Z5Aad8aKL8v8ZUmTikLWvMMvjhobyBHe3A9zm",
    "quality": 0.500496,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5DSNQRRFBsmpw9Ez36rj3816XdTq9b7rsdq27KhmbKKcUtJj",
    "cached": false
  },
  {
    "uid": 73,
    "owner": "5CFYQLfrhm4PQzfdmXGU2YysMVt4p5EARv5bmbuqMsh7L9Mk",
    "quality": 0.442767,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5CcK3MtAA3vX51fK5NY3MafqThMXrbnoX6GCBu1iWGs4imwL",
    "cached": false
  },
  {
    "uid": 82,
    "owner": "5GVui6ZpofmN8QAfT7oEijHLQoz28ZKWmPDtdEVNEu2k6qNe",
    "quality": 0.193472,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5G6wUYjqDJJXUkc5NWT2piydQSBJFuVak9mtCPMUqwByDGzc",
    "cached": false
  },
  {
    "uid": 110,
    "owner": "5Coiog4GttCzH1MN2KWZGbKyFkMkXSfLGCuKtpTBUcXNvxNu",
    "quality": 0.043697,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5Eex5C9wHUGBKfEi6ZzAyXKbXEnqjUydhbF6pLiEahTtV1gC",
    "cached": false
  },
  {
    "uid": 125,
    "owner": "5G9TxMVWn7RjtYjciQKcnG4kRXebTzGvzNksVHh7Bm7GQfMF",
    "quality": 0.11012,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5ECA8dQkwJMd4jKTSZHXS19SRZ8N1wQyiXFbr7o2Dy3Rjmzy",
    "cached": false
  },
  {
    "uid": 127,
    "owner": "5F96CYeDZdkyrwk9socjq83Rn3jsDAcmYeD7nzNwoTESGKtx",
    "quality": 0.112636,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5CLbM842Je1U2hWG78DgVszwM7Cb4C4gSMfuAWqkHVfwyUc5",
    "cached": false
  },
  {
    "uid": 145,
    "owner": "5DUM51MHQs6fAHRfTKBpzrHiReJq9RwNZxrk3HVkS8ebJTHK",
    "quality": 0.375048,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5FEqkBXYvYxWA4yvGBMPuAcXA8Egj44KbtQkyzFRRMe3zir5",
    "cached": false
  },
  {
    "uid": 194,
    "owner": "5FEjCm9dy1k9DKSq2Ui3jW12cQEYihYYDr4M2y8NT3f13p9S",
    "quality": 0.408373,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5FEm1meweWcvYcsWUZi6gto8i1F3GtVGQqzqAtMkvgntBovj",
    "cached": false
  },
  {
    "uid": 207,
    "owner": "5FyBy1yBnm1ZLoLGEskzXWLbsCuC9961fkLG1ZTs9DbcnpMB",
    "quality": 1.0,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5CSa1rZAzh8Nf9nT9wMBghE6DPzTFoEdWZaRXD6mdVBkVJhw",
    "cached": false
  },
  {
    "uid": 228,
    "owner": "5F6ULKWSWEmarSNZad2F9Hj7uAV9VJ5GeMgPXWjmMDGZiQWn",
    "quality": 0.164798,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5FAE5ByHSsV6VKFB8yy2YjG4K3rfUEd17XmktFh4DgG8qufX",
    "cached": false
  },
  {
    "uid": 254,
    "owner": "5C8WW14SqWCoc468Pdu8tffzSm2bE9encRxT9uSHbVg4adej",
    "quality": 0.534203,
    "latency_ms": 300.0,
    "uptime": 0.5,
    "coverage": 1.0,
    "fingerprint": "5CXtLcdfx14eBZbZvpqXjPPrknw2rgwwGBnHZcZJr34wJdfu",
    "cached": false
  },
  {
    "uid": 255,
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

