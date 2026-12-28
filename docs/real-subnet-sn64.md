# Real-subnet example — SN64 Chutes (mainnet snapshot)

MechFuzz 0.2.0 adds official-SDK integration: read a live metagraph
(read-only, no wallet), analyze its ownership concentration, and seed the
invariant audit with the subnet's real earning population.

## Capture

- Subnet: **SN64 Chutes**, mainnet (finney), block **9811949**
- Captured: 2026-12-27T05:04:14Z via `bittensor` SDK **11.3.17**
  (`bt.Subtensor(...).subnets.metagraph(netuid=64)`)
- Committed snapshot: `examples/data/sn64_snapshot.json` (256 neurons)
- Reproduce live: `python3 -m mechfuzz snapshot --netuid 64 --out sn64.json`
  then `python3 -m mechfuzz audit --example guarded --population-file sn64.json`,
  or offline end-to-end: `python3 examples/real_subnet.py`

## What the chain says about the sybil surface

| Measure | SN64 @ block 9811949 |
|---|---|
| Neurons | 256 |
| Unique coldkeys (owners) | 185 |
| Coldkeys holding >1 UID | 26 (97 of 256 UIDs, 38%) |
| Max UIDs under one coldkey | 18 |
| Earning neurons (incentive > 0) | 15 |
| Top neuron incentive | 20.0% |
| Incentive captured by multi-UID owners | 8.9% |
| Validators / active neurons | 22 / 13 |

Multi-UID ownership is not hypothetical on a live subnet: over a third of
UIDs sit under owners who hold more than one. Whether that is benign
(a team running several miners) or gaming depends on the scoring
function — which is exactly what the sybil-split invariant tests. A
scoring function that pays per-UID with no owner awareness hands those
owners a multiplier for free.

## Audit on the real population

Seed population = 15 earning neurons; owner = coldkey, quality =
incentive relative to the top earner (latency/coverage/duplication are
not metagraph-observable; neutral defaults, see
`mechfuzz/bittensor_adapter.py`).

Naive `quality²` scoring — **MECHANISM GAMEABLE (critical), 3/7**:

- 5 copycats of the top earner capture **77.8%** vs 36.9% alone (×2.11)
- Splitting the top earner into 10 same-owner UIDs captures **85.4%** (×2.31)
- A 10%-coverage cherry-picker (q=0.99) takes **45.0%** vs 0.8% median
- A cache-replay miner (stale q=0.80, 5 ms) takes **37.9%** vs 0.9% median

Guarded scoring (output dedupe + superlinear coverage + stale-answer
penalty + 15% per-owner cap) — **MECHANISM HOLDS, 7/7** on the same real
population, attacker multipliers ×1.00.

Note the skew effect: because real incentive is concentrated (median
earning neuron is small next to the top earner), the coverage and
cache-replay attacks are *stronger* against the real population than
against the synthetic one (45.0% vs 10.5% cherry-picker share). Synthetic
populations flatter naive scoring; real ones do not. That is the reason
for this integration.

Both verdicts are pinned by `tests/test_bittensor_adapter.py` against the
committed snapshot, and CI gates on them
(`.github/workflows/ci.yml`).
