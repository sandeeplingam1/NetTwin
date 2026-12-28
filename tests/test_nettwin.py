import json
import subprocess
import sys
import unittest
from pathlib import Path
from nettwin import analyze, audit_n_minus_one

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


class TestNMinusOne(unittest.TestCase):
    def test_redundant_campus(self):
        report = audit_n_minus_one(DATA)
        self.assertEqual(report["summary"], {
            "scenarios": 8, "baseline_reachable_flows": 1,
            "baseline_unreachable_flows": 0, "scenarios_with_transit_disconnection": 0,
            "scenarios_with_endpoint_disconnection": 2,
            "scenarios_with_reachable_path_change": 3,
        })
        core = next(s for s in report["scenarios"]
                    if s["failure"] == {"kind": "node", "node": "core-a"})
        self.assertEqual(core["impact_counts"]["higher_cost"], 1)
        self.assertEqual(core["affected_flows"][0]["scenario"]["path"],
                         ["access", "core-b", "service"])
        self.assertTrue(all(sum(s["impact_counts"].values()) == 1
                            for s in report["scenarios"]))

    def test_single_transit_node_and_bridge_links(self):
        topology = {
            "nodes": ["access", "core", "service", "isolated"],
            "links": [{"a": "access", "b": "core", "cost": 1},
                      {"a": "core", "b": "service", "cost": 1}],
            "flows": [{"source": "access", "destination": "service"},
                      {"source": "access", "destination": "isolated"}],
        }
        report = audit_n_minus_one(topology)
        self.assertEqual(report["summary"]["scenarios_with_transit_disconnection"], 3)
        self.assertEqual(report["summary"]["scenarios_with_endpoint_disconnection"], 2)
        self.assertEqual(report["summary"]["baseline_unreachable_flows"], 1)
        for scenario in report["scenarios"]:
            self.assertEqual(scenario["impact_counts"]["baseline_unreachable"], 1)
            self.assertEqual(sum(scenario["impact_counts"].values()), 2)

    def test_order_independent_and_equal_cost_reroute(self):
        topology = json.loads(json.dumps(DATA))
        topology["links"][-1]["cost"] = 1
        first = audit_n_minus_one(topology)
        topology["nodes"].reverse()
        topology["links"].reverse()
        for link in topology["links"]:
            link["a"], link["b"] = link["b"], link["a"]
        self.assertEqual(first, audit_n_minus_one(topology))
        core = next(s for s in first["scenarios"]
                    if s["failure"] == {"kind": "node", "node": "core-a"})
        self.assertEqual(core["impact_counts"]["rerouted"], 1)

    def test_no_flows(self):
        topology = {"nodes": ["a"], "links": [], "flows": []}
        report = audit_n_minus_one(topology)
        self.assertEqual(report["summary"]["scenarios"], 1)
        self.assertEqual(sum(report["scenarios"][0]["impact_counts"].values()), 0)

    def test_cli_and_conflicting_arguments(self):
        root = Path(__file__).resolve().parents[1]
        cmd = [sys.executable, str(root / "nettwin.py"),
               str(root / "examples/campus.json"), "--audit-n-1"]
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(result.stdout), audit_n_minus_one(DATA))
        for flag, value in (("--fail-node", "core-a"), ("--fail-link", "access,core-a")):
            result = subprocess.run(cmd + [flag, value], capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn("cannot be combined", result.stderr)
