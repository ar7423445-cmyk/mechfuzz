# Demo video script (~2.5 min)

Format: terminal screen recording + voiceover (or captions). 1080p,
large font, no personal data on screen.

**0:00–0:20 — Hook.**
"Your subnet scoring looks fine with honest miners. Mainnet miners are
not honest. This is MechFuzz — property-based adversarial testing for
Bittensor scoring functions."
Show README headline + measured-results table.

**0:20–1:00 — The naive validator fails.**
```bash
python3 -m mechfuzz audit --example vulnerable
```
Narrate: 5 copycats capture 41.1% of emission, ×3.94. Sybil split
×5.16. Cherry-picker beats honest miners. Verdict: MECHANISM GAMEABLE.
Point at minimal counterexample: "25 miners shrunk to 6 — paste this
into a regression test."

**1:00–1:40 — The guarded validator holds.**
```bash
python3 -m mechfuzz audit --example guarded
```
Same attacks, multiplier ×1.00, 6/6 invariants, exit code 0.
"Dedupe outputs, coverage-adjust, cap per owner — and MechFuzz proves
the fix instead of hoping."

**1:40–2:10 — Your code, your CI.**
Show `examples/my_validator.py`, then:
```bash
python3 -m mechfuzz audit --scoring examples.my_validator:score_miners \
    --format html --out report.html
```
Open report.html. "Exit code 1 gates CI, so a scoring change that
reopens a gaming hole never reaches testnet."

**2:10–2:30 — Close.**
"Zero dependencies, under a second, honest limits: we audit scoring
logic, we don't replicate Subtensor. MechFuzz — find the game before
mainnet plays it."
Show repo URL + Track 2 line.

Checklist before recording: fresh terminal, seed 7 default, no tokens/
paths with personal info, captions on, ≤3 min.

> Note (0.2.0, after the demo video): a seventh invariant
> (cache-replay resistance) and live-metagraph seeding via the
> bittensor SDK were added; guarded scoring now holds 7/7 on both the
> synthetic population and a real SN64 Chutes mainnet snapshot.
> See docs/real-subnet-sn64.md.
