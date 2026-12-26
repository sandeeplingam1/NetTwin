import json
import unittest
from pathlib import Path
from nettwin import analyze

DATA = json.loads((Path(__file__).resolve().parents[1] / "examples/campus.json").read_text())


class TestNetTwin(unittest.TestCase):
    def test_baseline(self):
        flow = analyze(DATA)["flows"][0]
        self.assertEqual(flow["baseline"]["path"], ["access", "core-a", "service"])
        self.assertEqual(flow["impact"], "unchanged")

    def test_node_failure(self):
        flow = analyze(DATA, ["core-a"])["flows"][0]
        self.assertEqual(flow["scenario"]["cost"], 3)
        self.assertEqual(flow["impact"], "higher_cost")

    def test_link_failure(self):
        flow = analyze(DATA, failed_links=[("core-a", "access")])["flows"][0]
        self.assertEqual(flow["impact"], "higher_cost")

    def test_disconnected(self):
        flow = analyze(DATA, ["core-a", "core-b"])["flows"][0]
        self.assertIsNone(flow["scenario"])
        self.assertEqual(flow["impact"], "disconnected")

    def test_unknown_failure_is_rejected(self):
        with self.assertRaises(ValueError):
            analyze(DATA, ["missing"])

    def test_equal_cost_reroute(self):
        topology = json.loads(json.dumps(DATA))
        topology["links"][-1]["cost"] = 1
        flow = analyze(topology, ["core-a"])["flows"][0]
        self.assertEqual(flow["impact"], "rerouted")

    def test_invalid_cost_is_rejected(self):
        topology = json.loads(json.dumps(DATA))
        topology["links"][0]["cost"] = 0
        with self.assertRaises(ValueError):
            analyze(topology)
