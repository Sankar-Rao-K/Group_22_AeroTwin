"""FastAPI application for the reference solver and PINN-run registry.

Run locally: uvicorn api.main:app --host 127.0.0.1 --port 8000
"""
from pathlib import Path
import os
from typing import Literal

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from .database import RunStore
from .reference import ReferenceService

ROOT=Path(__file__).resolve().parents[1]


def create_app(*, db_path=None, config=None):
    """Dependency injection keeps CI/demo runs isolated from the real database."""
    service=ReferenceService(config)
    store=RunStore(db_path or os.environ.get("AEROTWIN_DB",ROOT/"results"/"aerotwin.db"))
    app=FastAPI(title="AeroTwin Reference API",version="0.1.0",
                description="Local research prototype: finite-difference reference and unverified PINN run records.")
    app.add_middleware(CORSMiddleware,allow_origins=["http://localhost:5173","http://127.0.0.1:5173"],
                       allow_methods=["GET","POST"],allow_headers=["Content-Type"])

    @app.get("/health")
    def health():
        return {"status":"ok","service":"aerotwin-reference","prototype":True}

    @app.get("/reference/config")
    def configuration():
        return {"config":service.config,"config_sha256":service.config_hash,"alpha_m2_s":service.alpha,
                "duration_s":service.duration}

    @app.get("/reference/rod/profile")
    def rod(t:float|None=Query(default=None,ge=0,allow_inf_nan=False)):
        try:
            return service.rod_profile(service.duration if t is None else t)
        except ValueError as exc:
            raise HTTPException(422,str(exc)) from exc

    @app.get("/reference/plate/field")
    def plate(t:float|None=Query(default=None,ge=0,allow_inf_nan=False),
              case:Literal["partial","default"]="partial",
              resolution:Literal["legacy","aligned"]="legacy"):
        try:
            return service.plate_field(service.duration if t is None else t,case,resolution)
        except ValueError as exc:
            raise HTTPException(422,str(exc)) from exc

    @app.post("/runs/pinn",status_code=201)
    def add_pinn(payload:dict):
        try:
            run_id=store.add(payload)
        except ValueError as exc:
            raise HTTPException(422,str(exc)) from exc
        return store.get(run_id)

    @app.get("/runs/pinn")
    def list_pinn(limit:int=Query(default=50,ge=1,le=200),
                  case:Literal["rod_1d","rod_1d_day9","plate_partial_2d","plate_default_2d"]|None=None):
        return {"runs":store.list(limit,case)}

    @app.get("/runs/pinn/{run_id}")
    def get_pinn(run_id:int):
        row=store.get(run_id)
        if row is None:
            raise HTTPException(404,"Run not found")
        return row

    return app


app=create_app()
