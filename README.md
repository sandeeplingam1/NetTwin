# NetTwin

A dependency-free Python prototype for topology resilience analysis. Model a network using synthetic nodes, weighted links and service flows; compare baseline and failure scenarios without touching live devices.

## Quick start

Requires Python 3.10+.

```sh
python nettwin.py examples/campus.json
python nettwin.py examples/campus.json --fail-node core-a
python nettwin.py examples/campus.json --fail-link access,core-a
python -m unittest discover -s tests
```

The JSON report contains baseline and scenario paths, cumulative link costs and impact classification. Links are modeled as undirected with positive integer costs. Failed elements are removed before path calculation. No packets are transmitted.

## Model and boundaries

The engine uses Dijkstra shortest paths with deterministic lexical tie-breaking. This is a graph-level availability model, not a packet simulator, routing-protocol implementation or proof of network availability. Use synthetic topologies; do not commit production network layouts.

## Roadmap

- Capacity and utilization modeling.
- Shared-risk link groups and multi-failure scenarios.
- Topology import adapters and visual reporting.
- Routing-policy and protocol-aware extensions.
