"""FastAPI application entrypoint for Phase C7."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from phaseC.backend.api import routes_health, routes_results, routes_runs, routes_scenarios

app = FastAPI(
    title="AI-LEO Policy Simulator API",
    version="2.0-C7",
    description=(
        "Research-grade API for SGP4-based policy simulation, AI triage, and "
        "dashboard-ready exports. Non-operational."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3001",
        "http://127.0.0.1:3001",
        "http://localhost:4200",
        "http://127.0.0.1:4200",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(routes_health.router)
app.include_router(routes_scenarios.router)
app.include_router(routes_runs.router)
app.include_router(routes_results.router)


@app.get("/", include_in_schema=True)
def root() -> dict:
    return {
        "service": "AI-LEO Policy Simulator API",
        "version": "2.0-C7",
        "docs": "/docs",
        "health": "/health",
        "scenarios": "/scenarios",
        "note": (
            "Research-grade simulations only — not operational SSA, collision "
            "warnings, maneuver commands, or flight-safety recommendations."
        ),
    }
