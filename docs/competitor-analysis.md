# Competitor-first analysis (26 Dec 2026)

Reviewed public entries/patterns before choosing the idea, per our
competitor-first rule: do not repeat a method that is already crowded;
build differentiated, informed by the gap.

## What already exists in this hackathon's Track 2 space

1. **simnet** (bittensor-simnet) — a simulated chain plugging into the
   SDK's `substrate=` seam; unmodified miner/validator code runs
   in-process, Yuma 2/3, commit-reveal, adversarial scenarios. Very
   strong, deep SDK integration. Competing head-on = losing.
2. **TauSim** — deterministic Yuma Consensus stress-test: collusion
   cartel, weight copying, sybil, lazy validators; attacker share vs
   baseline, Gini, verdict. Fixed mechanism model.
3. **SubnetLab** — incentive-mechanism simulator: honest miners vs
   copycat/collusion/sybil/lazy against one reference scoring formula
   (`quality² × latency × uptime`) with two guardrails; measured table.
4. **Syndrome** (Track 1) — pattern to learn from: objective exact
   scoring, anti-gaming enumerated attack-by-attack, reproducibility
   (block-hash seeds), live testnet proof, quantified claim ("beats
   baseline by ~7%").

## Winning patterns (this + prior Ideathon: 150+ submissions)

- Objective, quantified claims over adjectives ("×5.16 emission", not
  "robust").
- Anti-gaming treated as a checklist with a named defense per attack.
- Reproducibility: seeds, deterministic runs, runnable PoC.
- Working artifact judges can run in minutes; honest limits section.
- Incentive design is 30% of judging — tools that de-risk mechanism
  design speak directly to the biggest criterion.

## The gap

All three Track 2 tools above simulate a mechanism *they* define.
None of the reviewed entries audits the **team's own scoring function**
as the system under test with mechanism-independent properties and
minimal counterexamples. That is exactly how property-based testing
(Hypothesis/QuickCheck) relates to example-based tests — and subnet
teams currently have no equivalent for incentive logic.

## Differentiation: MechFuzz

- Bring-your-own scoring function (`--scoring module:function`).
- Invariants, not scenarios: duplicate neutrality, sybil neutrality,
  coverage honesty, monotonicity, determinism/restart stability,
  well-formedness.
- Counterexample shrinking (25 → 6 miners) = regression-test-ready repro.
- CI gate exit codes; text/MD/JSON/HTML reports.
- Zero dependencies; runs in <1s; honest about not modelling Subtensor.

Risk: judges may reward SDK depth (simnet) over conceptual novelty.
Mitigation: quantified demo (naive ×3.94/×5.16 vs guarded ×1.00),
template adapter for real validator code, roadmap toward trace import.
