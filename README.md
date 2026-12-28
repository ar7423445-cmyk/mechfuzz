# MechFuzz — property-based adversarial testing for Bittensor scoring functions

**Track 2: Tools and Infrastructure** · 2026 Bittensor Global Hackathon (HackQuest)

Subnet teams simulate their mechanism, eyeball the weights, and ship.
Then mainnet miners copy the leader's outputs, split into sybil UIDs, and
answer only the easiest queries — and the emission follows the gaming,
not the work.

MechFuzz takes the other approach: **audit your actual scoring function
against incentive invariants**, the way property-based testing audits code.
Point it at your validator's scoring function; it generates adversarial
miner populations, checks properties that must hold for *any* sound
mechanism, and when one breaks it hands you a **minimal counterexample**
you can paste into a regression test. Exit code 1 on failure, so it gates
CI before a scoring change reaches testnet.

New in 0.2.0: seed the audit with a **real subnet's live metagraph**
through the official `bittensor` SDK (read-only — no wallet, no
transactions), so the attacks run against your subnet's actual ownership
and incentive shape instead of a synthetic population.

## Quick start

Zero dependencies, Python ≥ 3.10.

```bash
# Audit the built-in naive validator (fails, on purpose)
python3 -m mechfuzz audit --example vulnerable

# Audit the guarded reference validator (passes)
python3 -m mechfuzz audit --example guarded

# Audit YOUR scoring function
python3 -m mechfuzz audit --scoring my_validator:score_miners \
    --format html --out report.html
```

Your function receives a list of `MinerResponse`
(`uid, owner, quality, latency_ms, uptime, coverage, fingerprint`) and
returns `{uid: weight}`. See `examples/my_validator.py`.

## Audit against a real subnet

```bash
pip install 'mechfuzz[bittensor]'   # official SDK, optional extra

# Snapshot a live metagraph (read-only) + ownership-concentration summary
python3 -m mechfuzz snapshot --netuid 64 --out sn64.json

# Audit seeded with that real population (offline, reproducible)
python3 -m mechfuzz audit --example guarded --population-file sn64.json

# …or audit live in one step
python3 -m mechfuzz audit --scoring my_validator:score_miners --netuid 64
```

A committed example ships in the repo: `examples/data/sn64_snapshot.json`
is SN64 **Chutes** captured from mainnet at block 9811949
(2026-12-27, SDK 11.3.17). Run it end-to-end with
`python3 examples/real_subnet.py`. Seed population = the subnet's earning
neurons (incentive > 0); `owner` is the on-chain coldkey and `quality` is
incentive relative to the top earner. Latency/coverage/output-duplication
are not observable from a metagraph and use neutral defaults — the mapping
and its limits are documented in `mechfuzz/bittensor_adapter.py`.
Validator-epoch CSV traces work as seed populations too
(`--population-file trace.csv`).

## Measured results

Synthetic population (seed 7, 20 honest miners):

| Invariant | Naive `quality²` scoring | Guarded scoring |
|---|---|---|
| Duplicate-output neutrality (5 copycats) | ❌ 41.1% captured vs 10.4% alone (**×3.94**) | ✅ ×1.00 |
| Sybil-split neutrality (10 same-owner UIDs) | ❌ 53.8% vs 10.4% (**×5.16**) | ✅ ×1.00 |
| Coverage honesty (10% cherry-pick, q=0.99) | ❌ 10.5% vs 4.2% median honest | ✅ 0.1% |
| Cache-replay resistance (stale q=0.80, 5 ms) | ❌ 8.1% vs 4.3% median honest | ✅ 0.1% |
| Well-formed weights / determinism / monotonicity | ✅ | ✅ |
| **Verdict** | **MECHANISM GAMEABLE (critical)** | **MECHANISM HOLDS (7/7)** |

Real population (SN64 Chutes, block 9811949, 15 earning neurons of 256;
185 unique coldkeys, 26 coldkeys hold >1 UID — 97 UIDs, max 18 under one
coldkey):

| Invariant | Naive `quality²` scoring | Guarded scoring |
|---|---|---|
| Duplicate-output neutrality (5 copycats) | ❌ 77.8% vs 36.9% alone (**×2.11**) | ✅ ×1.00 |
| Sybil-split neutrality (10 same-owner UIDs) | ❌ 85.4% vs 36.9% alone (**×2.31**) | ✅ ×1.00 |
| Coverage honesty (10% cherry-pick, q=0.99) | ❌ 45.0% vs 0.8% median honest | ✅ 1.3% |
| Cache-replay resistance (stale q=0.80, 5 ms) | ❌ 37.9% vs 0.9% median honest | ✅ 1.0% |
| Well-formed weights / determinism / monotonicity | ✅ | ✅ |
| **Verdict** | **MECHANISM GAMEABLE (critical)** | **MECHANISM HOLDS (7/7)** |

The real-population run is pinned by tests
(`tests/test_bittensor_adapter.py`) so the verdicts cannot silently drift.
Full write-up: `docs/real-subnet-sn64.md`.

Every failure ships a shrunk counterexample (the synthetic copycat failure
reduces from 25 miners to 6) with exact inputs, so the bug is
reproducible, not anecdotal.

## Invariants checked

1. **Well-formed weights** — finite, non-negative, every miner covered.
2. **Determinism / restart stability** — same epoch in, same weights out;
   catches hidden state (EMA/history) that drifts after a validator restart.
3. **Monotonicity** — improving a miner's quality never reduces its share
   (40 randomized trials, or a sweep over every real miner).
4. **Duplicate-output neutrality** — cloning the best miner's outputs
   under fresh owners must not multiply its emission.
5. **Sybil-split neutrality** — splitting one miner into many same-owner
   UIDs must not multiply its pay.
6. **Coverage honesty** — answering only the easiest 10% of queries must
   not out-earn full-coverage miners.
7. **Cache-replay resistance** — replaying stale cached answers at
   near-zero latency must not out-earn honest miners.

Reports render as text, Markdown, JSON, or standalone HTML
(`--format`), for humans, launch proposals, or CI artifacts. A GitHub
Actions workflow (`.github/workflows/ci.yml`) runs the test suite
and gates on the guarded audit, synthetic and real-population alike.

## Why not another simulator?

Existing tools simulate a *fixed* mechanism (Yuma consensus, a reference
scoring formula, or the chain itself) and report attacker share. MechFuzz
is complementary: it treats **your** scoring code as the system under test
and checks mechanism-independent properties, returning minimal failing
inputs instead of aggregate statistics. Simulators tell you how much an
attack earns in their model; MechFuzz tells you which property your code
breaks, with the smallest population that proves it.

## Roadmap

- More strategies: latency spoofing, selective timeouts, weight-copying
  validators, collusion rings.
- Near-duplicate fingerprints (perturbed copies), not just exact matches.
- pytest plugin (`@mechfuzz.invariants`); badge for audited subnets.
- Adapter examples for common subnet templates (prompting, inference…).

## Honest limits

MechFuzz models one epoch of distilled miner responses — it does not
replicate Subtensor, Yuma consensus, bonds, or alpha/TAO economics. The
SDK integration is read-only metagraph access: no wallet, no
`set_weights`, no transactions, ever. A metagraph cannot observe answer
quality, latency, coverage, or output duplication, so a real-population
audit tests scoring logic against the subnet's real ownership/incentive
shape, not a replay of its queries. It finds scoring-logic holes before
testnet; it does not replace testnet or a security audit.

## Development

```bash
python3 -m unittest discover -s tests -v   # 17 tests, no chain access
```

MIT. Built during the 2026 Bittensor Global Hackathon (new code).
