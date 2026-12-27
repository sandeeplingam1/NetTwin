# NetTwin

A dependency-free Python prototype for topology resilience analysis. Model a network using synthetic nodes, weighted links and service flows; compare baseline and failure scenarios without touching live devices.

## Quick start

Compatible with Python 3.10+; use a supported Python 3.11+ release. CI tests Python 3.11 and 3.12.

```sh
python nettwin.py examples/campus.json
python nettwin.py examples/campus.json --fail-node core-a
python nettwin.py examples/campus.json --fail-link access,core-a
python -m unittest discover -s tests
```

The JSON report contains baseline and scenario paths, cumulative link costs and impact classification. Links are modeled as undirected with positive integer costs. Failed elements are removed before path calculation. No packets are transmitted.

## Interactive resilience lab

[**Launch the live resilience lab**](https://sandeeplingam1.github.io/NetTwin/)

Run the synthetic topology demo in your browser from the repository root:

```sh
python -m http.server 8000 --directory docs
```

Open http://localhost:8000. Toggle node and link failures, compare routes, and inspect service reachability. The browser model runs locally and does not contact network devices. Validate the demo model with `node --test tests/demo.test.mjs`.

## Model and boundaries

The engine uses Dijkstra shortest paths with deterministic lexical tie-breaking. This is a graph-level availability model, not a packet simulator, routing-protocol implementation or proof of network availability. Use synthetic topologies; do not commit production network layouts.

## Roadmap

- Capacity and utilization modeling.
- Shared-risk link groups and multi-failure scenarios.
- Topology import adapters and richer topology visualizations.
- Routing-policy and protocol-aware extensions.
