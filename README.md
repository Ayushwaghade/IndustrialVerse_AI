# IndustrialVerse AI

Predictive Maintenance and 3D Digital Twin platform for industrial equipment. Built with a Next.js + Three.js frontend and a FastAPI backend that compares CSV, JSON, and PDF sensor logs against rated machine specs, computes 7–180 day Weibull wear forecasts, and runs a 4-stage chained LLM diagnostic pipeline backed by ChromaDB.

## Architecture

- **Frontend (`frontend/`):** Next.js, React, TypeScript, `@react-three/fiber` / Three.js 3D machine viewer (`MachineViewer3D`) with component risk visualization.
- **Backend (`backend/`):** Python, FastAPI, SQLAlchemy, SQLite, LangChain, ChromaDB vector RAG (`dataset_logs`, `hitl_corrections`, `machine_logs`), and a deterministic physics degradation engine.

## Key Features

- Multi-format telemetry log parser (`CSV`, `JSON`, `PDF`) with 3-stage sensor key matching across 10 industrial machine types.
- 4-stage diagnostic pipeline: Failure Prediction → Root Cause Analysis → Maintenance Planning → Cost Modeling.
- Interactive 3D digital twin showing real-time component health scores and operator feedback loops.

## Prerequisites

- Python 3.10+
- Node.js 18+ and npm
- Google Gemini API key

## Local Setup

### 1. Backend (`backend/`)

```bash
cd backend
python -m venv venv
# Windows: venv\Scripts\activate | macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Add your GEMINI_API_KEY in backend/.env
python main.py
```

Or run with auto-reload via Uvicorn:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Run the end-to-end pipeline verification script:

```bash
python test_e2e_pipeline.py
```

### 2. Frontend (`frontend/`)

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:3000` in your browser.