# Agent Bricks Research & Analysis Assistant — Pro Full

A production-pattern demo for building **enterprise-grade AI agents** on **Databricks Agent Bricks**.

> **Business Value:** see **[BUSINESS.md](BUSINESS.md)** for KPIs, ROI model, and pilot plan.

## TL;DR
- Planner → Analyst + offline Judge, Vector Search (optional), cost/latency tracking, A/B models, Databricks Jobs, Streamlit UI.

## What Problem Does It Solve?
Bridges the gap between chat demos and production: reproducibility (Jobs/aliases), measurability (MLflow), governance (Secrets/UC), and evaluation (Judge).

## Why You Might Need It
- Prove enterprise readiness, compare models with cost visibility, create an evaluation harness, simple RAG, share credible reference.

## How It Works (Step-by-Step)
1) UI intake → 2) Planner (Prompt Registry) → 3) (Optional) Vector Search → 4) Analyst → 5) Judge (offline evals) → 6) Report builder → 7) MLflow metrics & artifacts → 8) UI preview.

## Scenarios We Cover
Checkout risk briefs, fraud/abuse patterns, promo ROI, partner ops exceptions, weekly security/infra briefs.

## Quick Start
```bash
make install
make ui
# Job mode: set DATABRICKS_HOST/TOKEN/JOB_ID and switch runner in UI
```

## What’s Inside
- app/ (UI, Jobs API client, local runner)
- notebooks/ (Planner+Analyst with cost/A-B/Vector Search, Report, Offline Evals)
- resources/ (prompts, samples)
- evals/ (dataset, rubric)
- jobs/ (job json)
- tests/ + CI

## Limitations & Roadmap
Minimal UI, small eval set; add dashboards, data contracts, RBAC, PDF export.

License: MIT
