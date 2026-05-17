"""FastAPI entry point.

Creates tables on startup, runs the seed once, and exposes the routers.
"""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import models  # noqa: F401  (registers ORM metadata)
from .database import Base, SessionLocal, engine
from .routers import analisis, atributos, exportar, mediciones, productos, unidades, variables
from .seed import run_seed


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        run_seed(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="CEP — Control Estadístico de Calidad Agroindustrial",
    version="0.1.0",
    description=(
        "API para Control Estadístico de Procesos aplicado a frutas y "
        "productos agroindustriales."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True,
)

app.include_router(unidades.router)
app.include_router(productos.router)
app.include_router(variables.router)
app.include_router(atributos.router)
app.include_router(mediciones.router)
app.include_router(analisis.router)
app.include_router(exportar.router)


@app.get("/", tags=["meta"])
def root() -> dict[str, str]:
    return {
        "app": "CEP",
        "docs": "/docs",
        "health": "ok",
    }
