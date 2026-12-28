"""Adapter/trace tests: pure mapping logic, no chain access needed.

The committed SN64 snapshot is real mainnet data (Chutes, block 9811949,
captured 2026-12-27 via bittensor SDK 11.3.17, read-only); these tests pin
the audit verdicts on that real population so they cannot silently drift.
"""
import os
import unittest

from mechfuzz import audit
from mechfuzz.bittensor_adapter import (
    analyze_ownership, neurons_from_metagraph, population_from_neurons,
    to_set_weights_args,
)
from mechfuzz.cli import main
from mechfuzz.examples import guarded_scoring, vulnerable_scoring
from mechfuzz.traces import load_population_file, load_snapshot

SNAPSHOT = os.path.join(os.path.dirname(__file__), "..",
                        "examples", "data", "sn64_snapshot.json")


def neuron(uid, coldkey, incentive, **kw):
    row = {"uid": uid, "hotkey": f"hk{uid}", "coldkey": coldkey,
           "incentive": incentive, "emission": 0.0, "active": True,
           "validator_permit": False, "axon": None, "rank": 0.0,
           "trust": 0.0, "consensus": 0.0, "dividends": 0.0,
           "total_stake": 0.0}
    row.update(kw)
    return row


class TestMapping(unittest.TestCase):
    def test_population_uses_coldkey_as_owner_and_relative_quality(self):
        pop = population_from_neurons([
            neuron(0, "alice", 0.20), neuron(1, "alice", 0.10),
            neuron(2, "bob", 0.0),  # not earning: excluded
        ])
        self.assertEqual([m.uid for m in pop], [0, 1])
        self.assertEqual(pop[0].owner, "alice")
        self.assertEqual(pop[0].quality, 1.0)
        self.assertEqual(pop[1].quality, 0.5)
        self.assertEqual(pop[0].fingerprint, "hk0")

    def test_population_rejects_empty_earning_set(self):
        with self.assertRaises(ValueError):
            population_from_neurons([neuron(0, "alice", 0.0)])

    def test_ownership_analysis_counts_multi_uid_owners(self):
        stats = analyze_ownership([
            neuron(0, "alice", 0.6), neuron(1, "alice", 0.1),
            neuron(2, "alice", 0.0), neuron(3, "bob", 0.3),
        ])
        self.assertEqual(stats["unique_coldkeys"], 2)
        self.assertEqual(stats["multi_uid_coldkeys"], 1)
        self.assertEqual(stats["max_uids_one_coldkey"], 3)
        self.assertAlmostEqual(stats["multi_uid_incentive_share"], 0.7)
        self.assertEqual(stats["earning_neurons"], 3)

    def test_legacy_column_metagraph_is_supported(self):
        class LegacyMetagraph:  # SDK v9/v10 shape
            hotkeys = ["hk0", "hk1"]
            coldkeys = ["alice", "bob"]
            I = [0.25, 0.75]
            E = [10.0, 30.0]
            active = [True, False]
            validator_permit = [False, True]

        rows = neurons_from_metagraph(LegacyMetagraph())
        self.assertEqual(rows[1]["coldkey"], "bob")
        self.assertEqual(rows[1]["incentive"], 0.75)
        self.assertTrue(rows[1]["validator_permit"])

    def test_set_weights_args_are_u16_shaped(self):
        args = to_set_weights_args({2: 3.0, 0: 1.0, 1: 0.0})
        self.assertEqual(args["uids"], [0, 2])  # zero dropped, sorted
        self.assertEqual(args["weights"], [16384, 49151])
        self.assertTrue(all(0 <= w <= 65535 for w in args["weights"]))


class TestRealSnapshot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot = load_snapshot(SNAPSHOT)
        cls.population, cls.label = load_population_file(SNAPSHOT)

    def test_snapshot_is_the_committed_mainnet_capture(self):
        self.assertEqual(self.snapshot["netuid"], 64)
        self.assertEqual(self.snapshot["name"], "Chutes")
        self.assertEqual(self.snapshot["block"], 9811949)
        self.assertEqual(len(self.snapshot["neurons"]), 256)
        stats = analyze_ownership(self.snapshot["neurons"])
        self.assertEqual(stats["unique_coldkeys"], 185)
        self.assertEqual(stats["max_uids_one_coldkey"], 18)
        self.assertEqual(stats["earning_neurons"], 15)
        self.assertEqual(len(self.population), 15)

    def test_naive_scoring_is_gameable_on_real_population(self):
        report = audit(vulnerable_scoring, population=self.population,
                       population_label=self.label)
        self.assertFalse(report.passed)
        failed = {r.name for r in report.failures}
        self.assertIn("duplicate-output neutrality", failed)
        self.assertIn("sybil-split neutrality", failed)
        self.assertIn("cache-replay resistance", failed)

    def test_guarded_scoring_holds_on_real_population(self):
        report = audit(guarded_scoring, population=self.population,
                       population_label=self.label)
        self.assertTrue(report.passed, [r.detail for r in report.failures])

    def test_cli_audit_with_population_file_gates(self):
        self.assertEqual(main(["audit", "--example", "guarded",
                               "--population-file", SNAPSHOT]), 0)
        self.assertEqual(main(["audit", "--example", "vulnerable",
                               "--population-file", SNAPSHOT]), 1)


if __name__ == "__main__":
    unittest.main()
