"""Thin HTTP client for the CEP backend."""
from __future__ import annotations

import os
from typing import Any

import requests

API_URL = os.getenv("CEP_API_URL", "http://localhost:8000")
TIMEOUT = 30


def _url(path: str) -> str:
    return f"{API_URL.rstrip('/')}{path}"


def _handle(resp: requests.Response) -> Any:
    if resp.status_code >= 400:
        try:
            detail = resp.json().get("detail", resp.text)
        except Exception:
            detail = resp.text
        raise RuntimeError(f"HTTP {resp.status_code}: {detail}")
    if resp.status_code == 204 or not resp.content:
        return None
    return resp.json()


def get(path: str, params: dict | None = None) -> Any:
    return _handle(requests.get(_url(path), params=params, timeout=TIMEOUT))


def post(path: str, json: dict | None = None, params: dict | None = None) -> Any:
    return _handle(requests.post(_url(path), json=json, params=params, timeout=TIMEOUT))


def patch(path: str, json: dict) -> Any:
    return _handle(requests.patch(_url(path), json=json, timeout=TIMEOUT))


def delete(path: str) -> Any:
    return _handle(requests.delete(_url(path), timeout=TIMEOUT))


def get_bytes(path: str) -> bytes:
    r = requests.get(_url(path), timeout=TIMEOUT)
    r.raise_for_status()
    return r.content


# ------------------- helpers convenientes ------------------------------------
def list_productos() -> list[dict]:
    return get("/productos")


def get_producto(pid: int) -> dict:
    return get(f"/productos/{pid}")


def list_unidades() -> list[dict]:
    return get("/unidades")


def list_variables(pid: int) -> list[dict]:
    return get(f"/productos/{pid}/variables")


def list_atributos(pid: int) -> list[dict]:
    return get(f"/productos/{pid}/atributos")


def list_lotes(pid: int) -> list[dict]:
    return get(f"/productos/{pid}/lotes")


def list_subgrupos(lote_id: int) -> list[dict]:
    return get(f"/lotes/{lote_id}/subgrupos")


def analisis_variable(variable_id: int, lote_id: int | None = None, tipo: str = "XR") -> dict:
    params: dict[str, Any] = {"tipo_grafico": tipo}
    if lote_id:
        params["lote_id"] = lote_id
    return get(f"/analisis/variable/{variable_id}", params=params)


def analisis_atributo(atributo_id: int, tipo: str = "P", lote_id: int | None = None) -> dict:
    params: dict[str, Any] = {"tipo_grafico": tipo}
    if lote_id:
        params["lote_id"] = lote_id
    return get(f"/analisis/atributo/{atributo_id}", params=params)


def dashboard(pid: int) -> dict:
    return get(f"/analisis/dashboard/{pid}")
