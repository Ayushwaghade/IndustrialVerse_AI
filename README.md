# IndustrialVerse AI

Predictive Maintenance and 3D Digital Twin platform for industrial equipment. Built with a Next.js + Three.js frontend and a FastAPI backend that compares CSV, JSON, and PDF sensor logs against rated machine specs, computes 7–180 day Weibull wear forecasts, and runs a 4-stage chained LLM diagnostic pipeline backed by ChromaDB.

## Architecture

- **Frontend (`frontend/`):** Next.js, React, TypeScript, `@react-three/fiber` / Three.js 3D machine viewer (`MachineViewer3D`) with component risk visualization.
- **Backend (`backend/`):** Python, FastAPI, SQLAlchemy, SQLite, LangChain, ChromaDB vector RAG (`dataset_logs`, `hitl_corrections`, `machine_logs`), and a deterministic physics degradation engine.

## Key Features

- Multi-format telemetry log parser (`CSV`, `JSON`, `PDF`) with 3-stage sensor key matching across 10 industrial machine types.
- 4-stage diagnostic pipeline: Failure Prediction → Root Cause Analysis → Maintenance Planning → Cost Modeling.
- Interactive 3D digital twin showing real-time component health scores and operator feedback loops.
