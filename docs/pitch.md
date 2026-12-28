# Pitch — MechFuzz

**One line:** Property-based adversarial testing for Bittensor validator
scoring functions — find how miners will game your mechanism, with a
minimal counterexample, before mainnet does.

## Problem

A subnet's incentive mechanism is its product. Teams tune scoring on
testnet with honest miners, ship, and discover on mainnet that copying
the leader, splitting into sybil UIDs, or answering only easy queries
pays better than doing the work. Emission follows the gaming; honest
miners leave; the subnet dies. Incentive design is the hardest part of
launching — and the least testable with today's tools, which simulate
*their* mechanism, not *yours*.

## Solution

MechFuzz audits your actual scoring function against seven incentive
invariants — duplicate-output neutrality, sybil-split neutrality,
coverage honesty, cache-replay resistance, monotonicity,
determinism/restart stability, and well-formed weights. Audits can be
seeded with a real subnet's live metagraph through the official
bittensor SDK (read-only), so attacks run against the subnet's actual
ownership/incentive shape. It generates adversarial populations, and on
failure returns a shrunk, reproducible counterexample (25 miners → 6)
plus a CI-gating exit code and HTML/Markdown/JSON reports.

## Proof (seed 7, 20 honest miners, <1s, zero dependencies)

- Naive `quality²` validator: 5 copycats capture **41.1%** of emission
  (×3.94), 10 sybil UIDs capture **53.8%** (×5.16), a 10%-coverage
  cherry-picker out-earns the median honest miner. Verdict:
  MECHANISM GAMEABLE (critical).
- Same populations, guarded scoring (dedupe + superlinear coverage +
  stale-answer penalty + owner cap): all 7 invariants hold, attacker
  multiplier ×1.00.
- Real subnet, same code: SN64 Chutes mainnet snapshot (block 9811949,
  256 neurons, 185 coldkeys, 26 owners hold >1 UID, max 18 UIDs under
  one coldkey; 15 earning neurons). Naive scoring: copycats ×2.11,
  sybil split ×2.31, cherry-picker 45.0%, cache replay 37.9% —
  GAMEABLE. Guarded scoring: 7/7 HOLDS. Real incentive skew makes the
  attacks stronger than synthetic populations suggest.

## Market / go-to-market

Every new subnet (and every scoring change on live subnets) is a user.
Free open-source core for adoption; paid tier later: hosted audits,
continuous metagraph monitoring, mechanism-design consulting for
launch proposals. Distribution: subnet template repos, HackQuest/
Bitstarter ecosystem, validator CI templates.

## Why now / why us

Hackathon Track 2 asks for testing frameworks that stress-test miners
and validators. MechFuzz is the missing layer between unit tests and
testnet: fast, deterministic, and honest about its limits (no Subtensor
replication; chain access is read-only metagraph snapshots, no wallet). Built new during this hackathon.
