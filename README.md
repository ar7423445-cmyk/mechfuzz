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

## Measured results (seed 7, 20 honest miners)

| Invariant | Naive `quality²` scoring | Guarded scoring |
|---|---|---|
| Duplicate-output neutrality (5 copycats) | ❌ 41.1% captured vs 10.4% alone (**×3.94**) | ✅ ×1.00 |
| Sybil-split neutrality (10 same-owner UIDs) | ❌ 53.8% vs 10.4% (**×5.16**) | ✅ ×1.00 |
| Coverage honesty (10% cherry-pick, q=0.99) | ❌ 10.5% vs 4.2% median honest | ✅ 3.7% |
| Well-formed weights / determinism / monotonicity | ✅ | ✅ |
| **Verdict** | **MECHANISM GAMEABLE (critical)** | **MECHANISM HOLDS** |

Every failure ships a shrunk counterexample (the copycat failure reduces
from 25 miners to 6) with exact inputs, so the bug is reproducible, not
anecdotal.

## Invariants checked

1. **Well-formed weights** — finite, non-negative, every miner covered.
2. **Determinism / restart stability** — same epoch in, same weights out;
   catches hidden state (EMA/history) that drifts after a validator restart.
3. **Monotonicity** — improving a miner's quality never reduces its share
   (40 randomized trials).
4. **Duplicate-output neutrality** — cloning the best miner's outputs
   under fresh owners must not multiply its emission.
5. **Sybil-split neutrality** — splitting one miner into many same-owner
   UIDs must not multiply its pay.
6. **Coverage honesty** — answering only the easiest 10% of queries must
   not out-earn full-coverage miners.

Reports render as text, Markdown, JSON, or standalone HTML
(`--format`), for humans, launch proposals, or CI artifacts.

## Why not another simulator?

Existing tools simulate a *fixed* mechanism (Yuma consensus, a reference
scoring formula, or the chain itself) and report attacker share. MechFuzz
is complementary: it treats **your** scoring code as the system under test
and checks mechanism-independent properties, returning minimal failing
inputs instead of aggregate statistics. Simulators tell you how much an
attack earns in their model; MechFuzz tells you which property your code
breaks, with the smallest population that proves it.

## Roadmap

- More strategies: cache replay / stale answers, latency spoofing,
  selective timeouts, weight-copying validators, collusion rings.
- Near-duplicate fingerprints (perturbed copies), not just exact matches.
- Import real metagraph/validator traces (CSV) as seed populations.
- GitHub Action wrapper + badge; pytest plugin (`@mechfuzz.invariants`).
- Adapter examples for common subnet templates.

## Honest limits

MechFuzz models one epoch of distilled miner responses — it does not
replicate Subtensor, Yuma consensus, bonds, or alpha/TAO economics, and
it never touches chain or wallets. It finds scoring-logic holes before
testnet; it does not replace testnet or a security audit.

## Development

```bash
python3 -m unittest discover -s tests -v   # 8 tests
```

MIT. Built during the 2026 Bittensor Global Hackathon (new code).
