import json
import unittest

from mechfuzz import audit
from mechfuzz.cli import main
from mechfuzz.examples import guarded_scoring, vulnerable_scoring
from mechfuzz.invariants import shrink
from mechfuzz.models import MinerResponse, shares
from mechfuzz.report import to_html, to_json, to_markdown, to_text
from mechfuzz.strategies import honest_population, with_copycats


class TestExamples(unittest.TestCase):
    def test_vulnerable_fails_critical_invariants(self):
        report = audit(vulnerable_scoring, target="vulnerable")
        self.assertFalse(report.passed)
        failed = {r.name for r in report.failures}
        self.assertIn("duplicate-output neutrality", failed)
        self.assertIn("sybil-split neutrality", failed)
        self.assertIn("coverage honesty (anti cherry-pick)", failed)

    def test_guarded_passes_everything(self):
        report = audit(guarded_scoring, target="guarded")
        self.assertTrue(report.passed, to_text(report))
        self.assertEqual(report.verdict(), "MECHANISM HOLDS")

    def test_counterexample_is_minimal_and_reproducible(self):
        report = audit(vulnerable_scoring)
        dup = next(r for r in report.results
                   if r.name == "duplicate-output neutrality")
        self.assertTrue(dup.counterexample)
        self.assertLess(len(dup.counterexample), 25)
        pop = [MinerResponse(**m) for m in dup.counterexample]
        result = shares(vulnerable_scoring, pop)
        combined = sum(v for uid, v in result.items())
        self.assertAlmostEqual(combined, 1.0, places=6)


class TestInvariants(unittest.TestCase):
    def test_stateful_scoring_fails_determinism(self):
        state = {"calls": 0}

        def drifting(population):
            state["calls"] += 1
            return {m.uid: m.quality * state["calls"] if m.uid == 0
                    else m.quality for m in population}

        report = audit(drifting)
        det = next(r for r in report.results
                   if r.name.startswith("determinism"))
        self.assertFalse(det.passed)

    def test_broken_weights_fail_well_formed(self):
        report = audit(lambda pop: {m.uid: float("nan") for m in pop})
        wf = next(r for r in report.results if r.name == "well-formed weights")
        self.assertFalse(wf.passed)

    def test_shrink_keeps_failure(self):
        base = honest_population()
        attacked = with_copycats(base, copies=5)
        best_uid = max(base, key=lambda m: m.quality).uid
        alone = shares(vulnerable_scoring, base)[best_uid]

        def fails(pop):
            honest = [m for m in pop if not m.owner.startswith("copycat")]
            alone_here = shares(vulnerable_scoring, honest)[best_uid]
            r = shares(vulnerable_scoring, pop)
            combined = r.get(best_uid, 0) + sum(
                r.get(m.uid, 0) for m in pop if m.owner.startswith("copycat"))
            return combined / alone_here > 1.25

        minimal = shrink(attacked, fails, {best_uid})
        self.assertTrue(fails(minimal))
        self.assertLess(len(minimal), len(attacked))


class TestCliAndReports(unittest.TestCase):
    def test_cli_exit_codes_gate_ci(self):
        self.assertEqual(main(["audit", "--example", "guarded"]), 0)
        self.assertEqual(main(["audit", "--example", "vulnerable"]), 1)
        self.assertEqual(
            main(["audit", "--example", "vulnerable", "--no-fail"]), 0)

    def test_report_formats(self):
        report = audit(vulnerable_scoring, target="vulnerable")
        self.assertIn("MECHANISM GAMEABLE", to_text(report))
        self.assertIn("| Invariant |", to_markdown(report))
        parsed = json.loads(to_json(report))
        self.assertFalse(parsed["passed"])
        self.assertIn("<table>", to_html(report))


if __name__ == "__main__":
    unittest.main()
