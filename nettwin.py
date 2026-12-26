"""Offline weighted-topology failure analysis."""
from __future__ import annotations

import argparse
import heapq
import json
from pathlib import Path
from typing import Any


def load_topology(data: Any) -> tuple[set[str], dict[tuple[str, str], int], list[tuple[str, str]]]:
    if not isinstance(data, dict):
        raise ValueError("topology must be an object")
    raw_nodes = data.get("nodes")
    if not isinstance(raw_nodes, list) or not raw_nodes or any(
        not isinstance(n, str) or not n.strip() or "," in n for n in raw_nodes
    ):
        raise ValueError("nodes must be nonempty string identifiers without commas")
    nodes = set(raw_nodes)
    if len(nodes) != len(raw_nodes):
        raise ValueError("duplicate nodes")
    links: dict[tuple[str, str], int] = {}
    flows: list[tuple[str, str]] = []
    for field in ("links", "flows"):
        if not isinstance(data.get(field), list):
            raise ValueError(f"{field} must be an array")
    for item in data["links"]:
        if not isinstance(item, dict):
            raise ValueError("each link must be an object")
        a, b, cost = item.get("a"), item.get("b"), item.get("cost")
        if not isinstance(a, str) or not isinstance(b, str) or a not in nodes or b not in nodes or a == b:
            raise ValueError("invalid link endpoints")
        if type(cost) is not int or cost <= 0:
            raise ValueError("link cost must be a positive integer")
        key = tuple(sorted((a, b)))
        if key in links:
            raise ValueError("duplicate undirected link")
        links[key] = cost
    for item in data["flows"]:
        if not isinstance(item, dict):
            raise ValueError("each flow must be an object")
        src, dst = item.get("source"), item.get("destination")
        if not isinstance(src, str) or not isinstance(dst, str) or src not in nodes or dst not in nodes:
            raise ValueError("invalid flow endpoints")
        flows.append((src, dst))
    return nodes, links, flows


def shortest_path(nodes, links, source, destination, failed_nodes=(), failed_links=()):
    available = nodes - set(failed_nodes)
    if source not in available or destination not in available:
        return None
    disabled = {tuple(sorted(x)) for x in failed_links}
    adj = {node: [] for node in available}
    for (a, b), cost in links.items():
        if a in available and b in available and (a, b) not in disabled:
            adj[a].append((b, cost))
            adj[b].append((a, cost))
    queue = [(0, (source,), source)]
    best = {}
    while queue:
        cost, path, node = heapq.heappop(queue)
        if node in best:
            continue
        best[node] = cost
        if node == destination:
            return {"path": list(path), "cost": cost}
        for neighbor, weight in adj[node]:
            if neighbor not in best:
                heapq.heappush(queue, (cost + weight, path + (neighbor,), neighbor))
    return None


def analyze(data, failed_nodes=(), failed_links=()):
    nodes, links, flows = load_topology(data)
    failed_nodes = set(failed_nodes)
    failed_links = {tuple(sorted(link)) for link in failed_links}
    if not failed_nodes <= nodes:
        raise ValueError("unknown failed node")
    if not failed_links <= links.keys():
        raise ValueError("unknown failed link")
    report = []
    for src, dst in flows:
        baseline = shortest_path(nodes, links, src, dst)
        scenario = shortest_path(nodes, links, src, dst, failed_nodes, failed_links)
        if baseline is None:
            impact = "baseline_unreachable"
        elif scenario is None:
            impact = "disconnected"
        elif scenario["cost"] > baseline["cost"]:
            impact = "higher_cost"
        elif scenario["path"] != baseline["path"]:
            impact = "rerouted"
        else:
            impact = "unchanged"
        report.append({"source": src, "destination": dst, "baseline": baseline,
                       "scenario": scenario, "impact": impact})
    return {"failed_nodes": sorted(failed_nodes), "failed_links": sorted(failed_links), "flows": report}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("topology", type=Path)
    parser.add_argument("--fail-node", action="append", default=[])
    parser.add_argument("--fail-link", action="append", default=[], metavar="A,B")
    args = parser.parse_args()
    try:
        data = json.loads(args.topology.read_text(encoding="utf-8"))
        links = [tuple(link.split(",")) for link in args.fail_link]
        if any(len(link) != 2 for link in links):
            raise ValueError("failed link requires two comma-separated endpoints")
        report = analyze(data, args.fail_node, links)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
