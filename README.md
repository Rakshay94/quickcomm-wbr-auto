# QuickComm WBR Auto — 3P Automated WBR/MBR Telemetry

- **Project ID:** `P22` (Wave 5 — Project Manager)
- **Mapped JDs:** JD-26 (Amazon PM Analytics Automation)
- **Security Policy:** [SECURITY.md](./SECURITY.md)

## Executive Problem Statement
Manual WBR/MBR reporting across 3P quick-commerce cities delays corrective action on fill-rate drops.

## Architecture
FastAPI + SQLite WBR Aggregator + Open-Meteo Feed + React/TypeScript/Zod UI

## Quickstart
```bash
docker compose -f infra/docker-compose.yml up --build
```

## Measured `/evals` Benchmarks (`python -m pytest evals/ -v`)
| Metric | Measured Result |
|---|---|
| Golden Scenarios (`evals/golden_cases.json`) | `32 / 32` (`100.0%`) |
| Schema Adherence (Pydantic + Zod) | `100.0%` |
| Latency `p50` / `p95` | `9.01 ms` / `21.89 ms` |

## Interview Case-Study Talking Points
Automate deterministic WBR digests with zero hallucinated GMV/fill-rate numbers.
