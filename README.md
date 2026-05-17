# CEP — Control Estadístico de Calidad para Frutas Agroindustriales

Sistema web para el **Control Estadístico de Procesos (SPC/CEP)** aplicado al
sector agroindustrial. Permite registrar datos de calidad, configurar
variables y atributos, generar gráficos de control, calcular índices de
capacidad y visualizar todo en un dashboard interactivo.

Productos precargados:

- Banano
- Mango Tommy Atkins
- Aguacate Hass
- Limón Tahití
- Naranja Valencia

> El sistema es **dinámico**: nuevos productos, variables, atributos y
> unidades se agregan desde la interfaz sin tocar el código.

## Arquitectura

```
CEP/
├── backend/      # FastAPI + SQLAlchemy + SQLite (cambiable a PostgreSQL)
└── frontend/     # Streamlit multipágina + Plotly
```

- **Backend (FastAPI):** API REST con endpoints para productos, variables,
  atributos, unidades, mediciones, análisis estadístico y exportación.
- **Frontend (Streamlit):** dashboard interactivo, formularios dinámicos
  y gráficos Plotly.
- **Persistencia:** SQLite por defecto (`cep.db`); para PostgreSQL solo
  cambia la variable de entorno `DATABASE_URL`.

## Requisitos

- Python 3.11+

## Cómo correrlo

### 1. Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Al primer arranque se crean las tablas y se carga el seed (5 frutas,
unidades, variables y atributos por defecto).

API docs: <http://localhost:8000/docs>

### 2. Frontend

En otra terminal:

```bash
cd frontend
pip install -r requirements.txt
streamlit run streamlit_app.py
```

El frontend usa por defecto `http://localhost:8000` como backend
(configurable con `CEP_API_URL`).

## Funcionalidades

| Módulo                  | Estado |
|-------------------------|--------|
| Productos (CRUD)        | ✔     |
| Variables continuas     | ✔     |
| Atributos discretos     | ✔     |
| Unidades dinámicas      | ✔     |
| Trazabilidad            | ✔     |
| Estadística descriptiva | ✔     |
| Pruebas de normalidad (SW, AD, KS) | ✔ |
| Gráficos de control X̄-R, X̄-S | ✔ |
| Gráficos P, NP, C, U    | ✔     |
| Cp, Cpk, Pp, Ppk        | ✔     |
| Reglas de Western Electric | ✔  |
| Dashboard interactivo   | ✔     |
| Exportación CSV/Excel   | ✔     |

## Notas académicas

- Las pruebas de normalidad y los gráficos de control siguen las
  constantes A2, A3, B3, B4, D3, D4 estándar de SPC.
- Cp/Cpk usan desviación estándar dentro de subgrupos
  (σ̂ = R̄/d2); Pp/Ppk usan desviación estándar global.
