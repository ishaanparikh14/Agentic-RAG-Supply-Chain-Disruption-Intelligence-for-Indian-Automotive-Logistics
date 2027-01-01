<div align="center">

# ASCI: Verified Supply Chain Disruption Response

### Carbon-aware routing, retrieval control and contingency resilience for India's automotive freight network

[![Python 3.11–3.13](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React 18](https://img.shields.io/badge/UI-React%2018%20%2B%20Vite%20%2B%20Tailwind-61DAFB.svg?logo=react&logoColor=black)](https://react.dev/)
[![OR-Tools + HiGHS](https://img.shields.io/badge/solvers-OR--Tools%20GLOP%20%2B%20HiGHS-4285F4.svg)](https://developers.google.com/optimization)
[![Tests](https://img.shields.io/badge/tests-239%20passing-2F7A4D.svg)](#running-the-tests)
[![Paper](https://img.shields.io/badge/paper-IEEE%20Access%20(submitted)-00629B.svg)](#research-paper)

**Every plan comes from an exact linear program that two independent solvers must agree on.**
Live disruption reports go in; verified, cited road-and-rail mitigation plans come out.

<img src="docs/screenshots/01_routes.png" alt="Routes page: every route from Chennai Port to Kia Penukonda, with the disruptions on each" width="100%"/>

</div>

---

## Contents

- [What it does](#what-it-does)
- [Research paper](#research-paper)
- [Key results](#key-results)
- [Screenshots](#screenshots)
- [How it works](#how-it-works)
- [The national network and its data](#the-national-network-and-its-data)
- [Quick start](#quick-start)
- [Manual setup](#manual-setup)
- [Configuration](#configuration)
- [Running the tests](#running-the-tests)
- [Benchmarks and reproduction](#benchmarks-and-reproduction)
- [REST API](#rest-api)
- [Repository layout](#repository-layout)
- [Limitations](#limitations)
- [Documentation](#documentation)
- [Citation](#citation)
- [Authors](#authors)

---

## What it does

When Cyclone Michaung stalled off the Tamil Nadu coast in December 2023, Chennai and Kamarajar ports were severely disrupted for several days. Car plants a few hours inland run on just-in-time parts buffers, so a planner had to decide quickly which cargo moves by road, which by rail, and through which gateway.

ASCI is a control tower for that decision. It:

1. **Watches live public feeds:** GDACS disaster alerts, Indian news (GDELT and Google News RSS), Open-Meteo weather at every network node, and IMF PortWatch daily ship calls at every port.
2. **Grounds each report on the network:** untrusted text is quarantined, and any report that doesn't name a real port, depot or plant is discarded.
3. **Plans a response:** a multicommodity linear program reroutes freight across 16 ports, 15 inland container depots (ICDs) and 15 vehicle plants, optionally hedging against tail risk with CVaR.
4. **Verifies the plan before showing it:** Google OR-Tools GLOP and HiGHS solve the same instance independently, and the plan must also pass capacity, conservation and demand checks (layers L1 to L3).
5. **Explains it:** a briefing and an "Ask ASCI" copilot in which every sentence is checked against the evidence and labelled *entailed*, *neutral* or *contradicted*.
6. **Leaves the decision to a person:** nothing executes automatically. An operator approves, edits or rejects each plan, and every decision is logged.

Three operator tools sit on the same verified solver:

| Tool | Question it answers |
|---|---|
| **Carbon-aware routing (Pareto frontier)** | What does each step towards faster delivery cost in money and CO₂e? |
| **Grounded, claim-audited copilot** | What is going on, and which of these sentences can I trust? |
| **Contingency resilience screen (N-1 and port pairs)** | Which facility, or pair of facilities, can the network least afford to lose? |

---

## Research paper

> **Verified Supply Chain Disruption Response: Carbon-Aware Routing, Retrieval Control, and Contingency Resilience**
> Ishaan Snehal Parikh, Abhiram K, Mohammed Aman Jukaku, Kasvi Gupta, Avishkar More, Pratiba D, K. N. Subramanya
> RV College of Engineering, Bengaluru. Manuscript submitted to *IEEE Access*, 2026.

The paper uses this codebase to ask four research questions, each answered against the same exact, dual-solved plan:

| | Question |
|---|---|
| **RQ1 Retrieval** | Does retrieving precedent recovery curves make the plan better, and can retrieval-quality metrics tell when it does? |
| **RQ2 Copilot** | Which wrong statements from a generator get past sentence-level audits and reach the operator? |
| **RQ3 Carbon** | How much does pricing carbon change a verified plan, and what drives emissions instead? |
| **RQ4 Contingency** | Which facilities and pairs of facilities matter most, and does the answer depend on the size of the shock? |

Because the planner is exact and every plan is checked by two solvers, the effect of each AI component on the decision can be measured without solver error getting in the way.

---

## Key results

All numbers below are from the paper. Synthetic cases are generated from fixed seeds; the Cyclone Michaung replay uses real PortWatch vessel calls.

**Verified core.** Across 347 single-event cases on three networks, both solvers returned the same objective every time, no plan breached a check, and reruns reproduced the plan exactly. Across 210,036 hindsight solves the largest relative gap between OR-Tools and HiGHS was 1.03 × 10⁻¹⁵. All 17 adversarial inputs (prompt injection, false entities, poisoned and stale playbooks, corrupt records) were caught, and a mutation harness detected all 12 injected plan faults.

| Network | Cases | Reproducible | Breaches | Solver gap | Latency per case (ms) |
|---|---:|---:|---:|---:|---:|
| `v0` core, 23 nodes | 80 | 100% | 0 | 0.000% | 10.6 |
| `v1` corridor, 118 nodes | 175 | 100% | 0 | 0.000% | 86.6 |
| `v2` national, 46 nodes | 92 | 100% | 0 | 0.000% | 25.2 |

**RQ3: Emissions follow speed, not price.** Leaving the fastest policy for the lowest-cost one cuts CO₂e by a median of 8% to 26% *and* lowers cost. A 500 USD/t carbon price then removes less than 1% more, because the cheapest plan is already within 1.3% of each network's emission floor. On the national network:

| Policy | Freight cost (USD/day) | CO₂e (t/day) | Avg. transit (h) | Rail share |
|---|---:|---:|---:|---:|
| Express Road | 246,224 | 303.3 | 11.1 | 35.1% |
| Speed Balanced | 238,420 | 281.3 | 11.6 | 40.7% |
| Lowest Cost | 235,152 | 270.4 | 11.9 | 42.5% |
| Max Green Rail (500 USD/t) | 235,250 | 269.5 | 11.9 | 42.5% |
| *Emission floor* | | *269.5* | | |

**RQ2: Lexical and neural checks miss different errors.** On 620 controlled claims, the lexical checker accepted 83% of claims with reversed meaning; the DeBERTa-v3 entailment model accepted 23.3% of claims with a wrong number. Adding a numeric guard to the model cut accepted wrong claims from 23.4% to 17.7% with no loss of true claims, and it is on by default. Neither check notices a correct number attached to the wrong facility; an exact-name binding check fixes that (6.1% accepted) but did not survive abbreviated names in a live-model test.

**RQ4: Rankings change with shock size, and neighbours fail together.** At an 85% capacity loss only Hazira changes the national plan; at full loss ten facilities matter and JNPA tops the list (+8.5% daily freight cost). Losing Chennai and Kamarajar *together* costs 2.8 to 8.7 times the sum of their single losses (for example 24.4% against 8.8% on the corridor network). A single-facility sweep of the national network takes 123 ms, and all 120 port pairs take 470 ms.

**RQ1: Perfect retrieval can still make plans worse.** On 600 distinct cases per network, always retrieving recovery precedents *raised* mean regret by 28% when outcomes ignored the precedents, even though Recall@5 was 1.00. Once outcomes follow the precedents the sign reverses (up to 38% lower regret), and no metric on the retrieved text can tell the two apart. A simple per-entity switch learned from outcome history tracks the better fixed policy. On the real Cyclone Michaung replay, retrieval lowered regret in 17 of 36 planning windows, raised it in one, and cut total regret by 7.8%.

**Risk-aware planning.** Planning against scenarios instead of a single expected one lowers regret by 60% to 73%. A CVaR objective then cuts per-case tail regret by 21% to 28% with no statistically detectable change in mean regret.

---

## Screenshots

Captured from the running app on live data with `python scripts/capture_screenshots.py`. Events, weather and port activity reflect the day of capture.

### Routes: source to destination
The landing page. Type a source and a destination (any port, depot or plant) and get every practical road and rail route, with distance, time, cost per TEU, and the disruptions at each stop: live events, weather alerts and PortWatch call drops. Clear routes come first. *(Shown at the top of this page.)*

### Overview
The pipeline status from intake to briefing, the live-sync result, key figures for the current plan, the national flow map with the disrupted epicentre, measured PortWatch port calls against their 90-day mean, and the plan's commodity diversions.

<img src="docs/screenshots/02_overview.png" alt="Overview page" width="100%"/>

### Network
All 46 nodes and 173 links on the map, gateway throughput and plant demand, a facilities directory, and the N-1 pre-mortem single-point-of-failure heatmap.

<img src="docs/screenshots/03_network.png" alt="Network page" width="100%"/>

### Forecast
Measured IMF PortWatch vessel calls, a 7-day seasonal Holt-Winters forecast per port with 90% split-conformal bands, plant time-to-line-stop from the current plan, and live weather at every node.

<img src="docs/screenshots/04_forecast.png" alt="Forecast page" width="100%"/>

### Risk
Live status of each feed (GDACS, news, weather, PortWatch), weather tiles for every node, the corroborated incidents grounded on the network, and a workbench for pasting a real report.

<img src="docs/screenshots/05_risk.png" alt="Risk page" width="100%"/>

### Optimise: one plan, solved twice
Solver, risk objective and controller settings, before-and-after exposure, the mode split, the L1 to L3 assertions, decision approval and a what-if sandbox.

<img src="docs/screenshots/06_optimise.png" alt="Optimise page" width="100%"/>

### Cost vs. carbon Pareto frontier
Six operating policies from Express Road to Max Green Rail, each an exact dual-solved LP, with daily cost, CO₂e, rail share and transit time.

<img src="docs/screenshots/07_pareto.png" alt="Speed vs cost vs carbon Pareto frontier" width="100%"/>

### Records
Network provenance (21 cited sources and the 5 model assumptions), the cited executive briefing, evidence search, operator traces, benchmark results, and Excel/CSV export.

<img src="docs/screenshots/08_records.png" alt="Records page" width="100%"/>

### Ask ASCI copilot
Answers from the live state; each sentence is audited by the entailment checker and shown with its label, confidence and citation.

<img src="docs/screenshots/09_copilot.png" alt="Ask ASCI copilot with sentence-level entailment audit" width="100%"/>

---

## How it works

```mermaid
flowchart LR
    subgraph Feeds["Live public feeds"]
        G[GDACS alerts]
        N[GDELT / news RSS]
        W[Open-Meteo weather]
        P[IMF PortWatch AIS]
    end
    A["<b>A. Perception</b><br/>quarantine text,<br/>ground entity IDs"]
    B["<b>B. Corridor risk</b><br/>path risk,<br/>BPR propagation"]
    C["<b>C. Controller</b><br/>masked policy:<br/>retrieve, grade, rewrite"]
    D["<b>D. Plan and verify</b><br/>scenario LP, two solvers,<br/>checks L1 to L3"]
    E["<b>E. Control tower</b><br/>briefing, copilot,<br/>decision trace"]
    G & N & W & P --> A --> B --> C --> D --> E
    D -.-> T1[Carbon-aware routing]
    D -.-> T2[Contingency screen]
    E -.-> T3[Grounded copilot]
    C -. "scenarios only; flows come only from the LP" .-> D
```

| Stage | What happens |
|---|---|
| **A. Perception** | Headlines and text are wrapped as untrusted data, parsed into a typed schema (event type, entity, severity, duration) and resolved against the canonical entity registry. Ungrounded events are dropped. |
| **B. Corridor risk** | Each gateway-to-plant path is scored on exposure, concentration and criticality; delays spread through a BPR volume-delay congestion model. |
| **C. Controller** | A retrieval controller (no retrieval, fixed, rule router, always full, a learned masked MLP, or an LLM planner) decides how much evidence to gather, then builds expected, severe and rapid-recovery scenarios. It can only change the scenario set, never the flows. |
| **D. Plan and verify** | The multicommodity LP minimises expected cost plus CVaR with unmet-demand, spill and line-stop penalties. OR-Tools GLOP and HiGHS must agree, and the plan must pass schema, grounding, capacity, conservation, demand and line-stop checks. |
| **E. Control tower** | A briefing in which every sentence cites a retrieved passage and must be entailed by it, an operator copilot under the same discipline, and an append-only decision trace. |

Every stage takes and returns an immutable state object, so any plan can be traced back to the event, evidence and operator sequence behind it.

---

## The national network and its data

The served platform runs on `v2_india`, a national network built from public data by [`scripts/build_india_network.py`](scripts/build_india_network.py):

- **16 container ports** (JNPA, Mundra, Chennai, Kolkata, Visakhapatnam, Vizhinjam and others). Locations and daily ship calls come from IMF PortWatch; daily TEU capacity is the published FY2025-26 throughput divided by 365.
- **15 CONCOR inland container depots**, from Tughlakabad to Irugur.
- **15 car and commercial-vehicle plants** with cited installed capacities (Maruti Suzuki's 2026 stock-exchange filing, company pages).
- **173 road and rail links.** Road distances come from OSRM over OpenStreetMap, capacity from IRC:64-1990, truck speed from a 2026 government study, and freight cost from DPIIT/NCAER.

Live data (events, weather, port activity, the USD/INR rate) is fetched at run time. If a live source is unreachable it is reported as unavailable and is never silently replaced with sample data. Five values have no public measurement and are explicit model parameters, listed in the app under *Records → Data sources* and in `data/seeds/india_sources.json`: TEU per vehicle, days of inventory cover, tonnes per TEU, TEU per trailer, and rail rakes per day. See [`docs/DATA_PROVENANCE.md`](docs/DATA_PROVENANCE.md) for the full breakdown.

Two synthetic South India graphs are kept for the benchmarks: `v0_core` (23 nodes, 42 links) and `v1_corridor` (118 nodes, 364 links).

---

## Quick start

**Requirements:** Python 3.11 to 3.13, Node.js 18 or newer (22 recommended), Git, and an internet connection for live feeds. No API keys are needed.

```bash
git clone https://github.com/ishaanparikh14/Agentic-RAG-Supply-Chain-Disruption-Intelligence-for-Indian-Automotive-Logistics.git
cd Agentic-RAG-Supply-Chain-Disruption-Intelligence-for-Indian-Automotive-Logistics
python start.py --open
```

On Windows you can double-click **`start.bat`**; on macOS and Linux run **`./start.sh`**.

The launcher uses only the standard library. It creates a `.venv`, installs the Python dependencies, builds the UI, checks your configuration and internet access, starts the server, and prints the links. Open **http://127.0.0.1:8000**, click **Sync feeds** to pull live reports, then try the **Routes** page.

| Option | Effect |
|---|---|
| `python start.py --check` | Report what is missing or not working, without starting |
| `python start.py --open` | Also open the app in the browser |
| `python start.py --dev` | Also start the Vite dev server with hot reload on :5173 |
| `python start.py --ml` | Also install the optional neural RAG and NLI models (about 800 MB on first run) |
| `python start.py --port 8010` | Use another port |
| `python start.py --demo` | Load the bundled **sample** feeds for offline demos (made-up data; never present it as real) |

---

## Manual setup

```bash
# 1. Python environment
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
pip install -e ".[dev]"            # test tools; add ",ml" for the neural models, ",geo" for OSMnx

# 2. Configuration (optional; defaults work offline and without keys)
cp .env.example .env               # Windows: copy .env.example .env

# 3. Frontend build (served by the backend)
cd frontend && npm install && npm run build && cd ..

# 4. Run
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

For frontend hot reload, keep the backend running and start `npm run dev` in `frontend/`; Vite proxies API calls to port 8000 and serves the app on **http://localhost:5173**.

**Docker:**

```bash
docker build -t asci-core .
docker run --rm -p 8000:8000 asci-core
```

---

## Configuration

Everything is optional. Copy `.env.example` to `.env` and set only what you need.

| Variable | Default | Purpose |
|---|---|---|
| `ASCI_NETWORK_SCALE` | `v2_india` | `v2_india` (national), `v1_corridor` or `v0_core` (benchmark graphs) |
| `ASCI_DATA_DIR` | `./local_data` | Folder for the SQLite stores, FAISS index and JSONL traces; empty means in-memory |
| `ASCI_LLM_PROVIDER` | `auto` | `auto`, `groq`, `gemini`, `openai`, `ollama` or `deterministic` |
| `GROQ_API_KEY` / `GEMINI_API_KEY` / `OPENAI_API_KEY` | unset | LLM briefings and copilot; without a key the deterministic template path is used |
| `OLLAMA_HOST` | unset | Local open-weight models, e.g. `http://localhost:11434` |
| `ASCI_NLI_ENABLED` | `1` | DeBERTa-v3 sentence entailment (falls back to the lexical checker if the model is not installed) |
| `ASCI_OFFLINE` | `0` | `1` forces offline components (hashed encoder, lexical grader) as used in the paper's retrieval studies |
| `ASCI_LIVE_POLL_INTERVAL_SECONDS` | `0` | Background feed polling interval; `0` means manual **Sync feeds** only |
| `TOMTOM_API_KEY` | unset | Optional live highway traffic speeds |
| `ASCI_API_KEY` / `ASCI_CORS_ORIGINS` | unset | Deployment gate (shared `X-API-Key`) and allowed browser origins |

---

## Running the tests

```bash
python -m pytest tests -q
```

All 239 tests pass, covering the registry, ingestion adapters, all five stages, the dual-solver verifier, fault mutation (Gate G3), the learned policy (Gate G4), the national network, the routes endpoint, forecasting, entailment, neural RAG and the benchmark suites.

End-to-end rehearsals:

```bash
python scripts/rehearse_demo.py            # API walkthrough on live data (add --offline without internet)
python scripts/rehearse_demo_ui.py         # browser click-through with Playwright; fails on any UI or HTTP error
python scripts/capture_screenshots.py      # regenerates the screenshots in docs/screenshots/
```

The browser scripts need `pip install playwright && playwright install chromium` and a built frontend.

---

## Benchmarks and reproduction

One command runs suites S1 to S4 and S6, ablation studies 1 to 9 on both benchmark graphs, and the full regression suite. It then writes booktabs LaTeX tables, pgfplots figures and a Gate G5 report:

```bash
export ASCI_OFFLINE=1 PYTHONPATH=src          # Windows PowerShell: $env:ASCI_OFFLINE=1; $env:PYTHONPATH="src"
python scripts/run_all_benchmarks.py --output-dir artifacts/gate_g5
python scripts/run_all_benchmarks.py --quick  # reduced case counts for a smoke test
```

| Script | What it runs |
|---|---|
| `scripts/run_suite_s1.py` | S1: single-event core benchmark, reproducibility and latency |
| `scripts/run_suite_s2.py` | S2: cascading multi-day timelines |
| `scripts/run_suite_s6.py` | S6: Cyclone Michaung backtest on real PortWatch calls |
| `scripts/run_ablations.py` | Ablation studies 1 to 9 (retrieval control, risk, propagation and others) |
| `scripts/build_india_network.py` | Rebuilds the national network from public sources (`--offline` reuses the cache) |

Study 6 replays recorded LLM planner responses from `local_data/llm_planner_cache/`, which is not in Git. Without that folder it is reported as blocked, not simulated. Pass `--record-llm` with a configured provider (including a local Ollama model) to record new responses.

**Offline container run (Gate G5):**

```bash
docker run --rm --network none \
  -v "$PWD/artifacts:/app/artifacts" \
  -v "$PWD/local_data/llm_planner_cache:/app/local_data/llm_planner_cache:ro" \
  asci-core python scripts/run_all_benchmarks.py --output-dir /app/artifacts/gate_g5
```

---

## REST API

Interactive documentation is at **http://127.0.0.1:8000/docs** while the server runs. The main endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health`, `/registry`, `/network`, `/sources` | Status, entities, links and data provenance |
| POST | `/ingest/live` | Pull live GDACS, news, weather and PortWatch data and ground new events |
| GET/POST | `/events`, `/events/{id}/plan` | List events; run the pipeline and return a verified plan |
| GET | `/routes?source=…&destination=…` | Every route between two places, with the disruptions on each |
| POST | `/optimize/pareto` | Speed vs. cost vs. carbon frontier over six policies |
| POST | `/copilot/ask` | Grounded, sentence-audited answers |
| GET | `/network/vulnerability` | N-1 contingency screen |
| GET | `/ports/activity`, `/ports/{id}/forecast` | Measured PortWatch calls and conformal forecasts |
| POST | `/decisions`, `/whatif`, `/outcomes` | Operator decisions, what-if runs and realised outcomes |
| GET | `/traces/{session_id}`, `/export/workbook` | Audit trace and Excel export |

```bash
curl -X POST localhost:8000/optimize/pareto -H "Content-Type: application/json" \
     -d '{"risk_mode": "DETERMINISTIC"}'
curl -X POST localhost:8000/copilot/ask -H "Content-Type: application/json" \
     -d '{"question": "Which plant has the lowest cover?", "enable_llm": false}'
curl "localhost:8000/network/vulnerability?shock_severity=0.85&duration_days=4.0"
curl "localhost:8000/routes?source=Mundra&destination=Maruti%20Manesar"
```

See [`docs/API_REFERENCE.md`](docs/API_REFERENCE.md) for schemas.

---

## Repository layout

```
Agentic-RAG-Supply-Chain-Disruption-Intelligence-for-Indian-Automotive-Logistics/
├── backend/app/main.py          ASGI entry point (uvicorn backend.app.main:app)
├── src/asci/
│   ├── api/                     FastAPI app, routes, Pareto, copilot and vulnerability endpoints
│   ├── core/                    Immutable pipeline state, contracts, canonical entity registry
│   ├── ingestion/               GDACS, GDELT/RSS, Open-Meteo and PortWatch adapters; ingestion daemon
│   ├── stages/                  Stages A to E: perception, risk, controller, optimiser/verifier, dashboard
│   ├── policy/                  Learned masked MLP controller, oracle, LLM planner
│   ├── llm/                     Provider-neutral LLM client, briefing generator, entailment
│   ├── uskl/                    Event, graph, vector (FAISS), time-series and decision stores; forecasting
│   └── benchmarks/              Suites S1 to S6 and ablation studies
├── frontend/                    React 18 + TypeScript + Vite + Tailwind UI (Leaflet map, Cytoscape graph)
├── data/
│   ├── seeds/                   Network seeds (v0_core, v1_corridor, v2_india) and provenance
│   └── feeds/                   Sample feeds for offline demos only (made-up data)
├── scripts/                     Launch, benchmark, rehearsal, screenshot and network-build scripts
├── tests/                       Unit and integration tests (239)
├── docs/                        Setup, architecture, API, provenance and project guides; screenshots
├── start.py / start.bat / start.sh   One-command launcher
└── Dockerfile                   Multi-stage image (Node build, then Python runtime)
```

---

## Limitations

These are drawn from the paper and should be read before using any number:

- **Simulated outcomes.** Apart from the Cyclone Michaung replay, evaluation cases are seeded synthetic events, and regret is computed with the same linear program that produces plans, not from observed economic outcomes. The real-data replay covers one cyclone at two ports.
- **Offline retrieval in the studies.** The retrieval results use a hashed encoder, a lexical grader and a lexical entailment checker. The copilot audit's claims come from the deterministic template path; a live language model may make subtler errors.
- **Model parameters.** Plant parts demand, inventory cover and rail frequency are assumptions, so inventory and line-stop figures are model outputs.
- **Contingency scope.** The screen removes one facility or two ports at a time; it does not model cascading failures, and national-network depots have no declared capacity.
- **Carbon frontier.** Results hold for these topologies and the published GLEC emission factors; a network with new rail links would give a different frontier.
- **Statistics.** Cases come from 17 anchor entities. After entity-clustered bootstrap and Holm correction, the core network's retrieval effect is not distinguishable from clustering noise, and case-level intervals should be read as exploratory.

**Ethics.** The system suggests how freight should be rerouted during disasters, so nothing is executed automatically: every plan is verified, shown with its evidence, and released only after a person signs off. Per-facility contingency results could be misread as a target list, so the screen is meant as an internal planning tool. All data is public or synthetic, and no personal data is processed.

---

## Documentation

| Document | Contents |
|---|---|
| [`docs/SETUP.md`](docs/SETUP.md) | Detailed installation, environment and benchmark commands |
| [`docs/PROJECT_GUIDE.md`](docs/PROJECT_GUIDE.md) | Tour of every page, a 10-minute demo flow and the change log |
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | The five-stage pipeline, LP formulation and dual-solver verification |
| [`docs/NOVELTY_FEATURES.md`](docs/NOVELTY_FEATURES.md) | Pareto optimiser, NLI-verified copilot and N-1 vulnerability screen |
| [`docs/DATA_PROVENANCE.md`](docs/DATA_PROVENANCE.md) | What is live, what is static, and what is assumed |
| [`docs/API_REFERENCE.md`](docs/API_REFERENCE.md) | REST endpoints and payloads |
| [`docs/PROJECT_CONTEXT.md`](docs/PROJECT_CONTEXT.md) | State invariants and store contracts |
| [`adaptive_supply_chain_intelligence_prd.md`](adaptive_supply_chain_intelligence_prd.md) | The product requirements document |

---

## Citation

If you use this code or its results, please cite:

```bibtex
@article{parikh2026verified,
  title   = {Verified Supply Chain Disruption Response: Carbon-Aware Routing,
             Retrieval Control, and Contingency Resilience},
  author  = {Parikh, Ishaan Snehal and K, Abhiram and Jukaku, Mohammed Aman and
             Gupta, Kasvi and More, Avishkar and D, Pratiba and Subramanya, K. N.},
  journal = {IEEE Access},
  note    = {Manuscript submitted},
  year    = {2026}
}
```

---

## Authors

| Name | Affiliation |
|---|---|
| **Ishaan Snehal Parikh** (corresponding, ishaansnehalp.cs24@rvce.edu.in) | Dept. of Computer Science and Engineering, RV College of Engineering |
| **Abhiram K** | Dept. of Information Science and Engineering, RV College of Engineering |
| **Mohammed Aman Jukaku** | Dept. of Information Science and Engineering, RV College of Engineering |
| **Kasvi Gupta** | Dept. of Computer Science and Engineering, RV College of Engineering |
| **Avishkar More** | Dept. of CSE (Cyber Security), RV College of Engineering |
| **Pratiba D** (Associate Professor) | Dept. of Computer Science and Engineering, RV College of Engineering |
| **K. N. Subramanya** (Principal) | Dept. of Industrial Engineering and Management, RV College of Engineering |

The authors thank the Department of Computer Science and Engineering, RV College of Engineering, Bengaluru, for compute and advising support.

Data sources: [IMF PortWatch](https://portwatch.imf.org), [GDACS](https://www.gdacs.org), [GDELT](https://www.gdeltproject.org), [Open-Meteo](https://open-meteo.com), [OpenStreetMap](https://www.openstreetmap.org) and [OSRM](https://project-osrm.org), and the ECB reference rate via [Frankfurter](https://www.frankfurter.app). See *Records → Data sources* in the app for all 21 citations.
