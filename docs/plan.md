# Plan — MechFuzz (Track 2), deadline 19 Jan 2027 23:59 UTC+8

Account + wallet: already set up by golem (26 Dec). **No publish/submit
without golem's explicit approval.** Prize pool $17,000 total, USDC,
KYC/sanctions check for winners.

## Done (26 Dec 2026)

- [x] Competitor-first review (simnet / TauSim / SubnetLab / Syndrome)
- [x] Differentiated concept: property-based audit of own scoring fn
- [x] Prototype: 6 invariants, 5 adversarial strategies, shrinker,
      CLI + CI exit codes, text/MD/JSON/HTML reports, 8 tests passing
- [x] Quantified demo: naive ×3.94 copycat / ×5.16 sybil vs guarded ×1.00
- [x] README, pitch, demo script drafts

## Next steps (need golem approval where marked)

1. **GitHub repo** — confirm reporting GitHub account first
   (old `sarabai` restricted; `ar7423445-cmyk` unconfirmed), then
   publish repo + enable CI. *(approval)*
2. **Harden prototype** (before ~10 Jan):
   - cache-replay + latency-spoof + selective-timeout invariants
   - near-duplicate (perturbed fingerprint) strategy
   - CSV trace import for seed populations
   - more tests; seed sweep table in README
3. **Demo video** (~2–3 min, script in `docs/demo-script.md`):
   record terminal run vulnerable → guarded → own-function template.
   *(approval of final cut)*
4. **HackQuest submission**: project overview, Track 2, repo link,
   demo video, pitch (`docs/pitch.md`). Roster locks at deadline.
   *(approval)*
5. Keep repo live/unchanged after submission until winners announced.

## Risks / honest odds

- simnet is a deep, polished Track 2 entry; TauSim/SubnetLab cover the
  generic simulator angle. Our edge is concept + counterexamples + CI,
  not SDK depth. Realistic: competitive, not favourite.
- Judging: incentive design 30%, technical execution 25%, market 15%.
  Pitch must tie MechFuzz to launch risk (emission captured by gaming
  = subnet death), not just "testing tool".
- KYC for payout: standard verification; no passport on file — check
  what HackQuest/USDC payout actually requires before deadline.
