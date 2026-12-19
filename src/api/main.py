"""SupplyIQ API: bounded, read-only endpoints over generated analytics artifacts."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator

from config import config as cfg
from src.ingestion.load_raw import get_connection
from src.llm.ai_analyst import ask as ai_ask

app = FastAPI(
    title="SupplyIQ API",
    description="AI-Powered Supply Chain Risk & Decision Intelligence Platform",
    version="1.1.0",
)

# Restrict browser origins by default; deployments can explicitly add their frontend URL.
CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS", "http://localhost:8501,http://127.0.0.1:8501"
    ).split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)


def _load_json(name: str):
    path = cfg.PROCESSED_DIR / name
    if not path.is_file():
        raise HTTPException(
            status_code=503,
            detail=f"{name} not found -- run scripts/run_pipeline.py first.",
        )
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise HTTPException(
            status_code=503, detail=f"{name} is unavailable or invalid; rerun the pipeline."
        ) from exc


def _database_ready() -> bool:
    try:
        conn = get_connection()
        try:
            conn.execute("SELECT 1")
            return True
        finally:
            conn.close()
    except Exception:
        return False


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)

    @field_validator("question")
    @classmethod
    def question_must_not_be_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("question must contain non-whitespace text")
        return value


class AnalyzeRequest(BaseModel):
    entity_type: str = Field(min_length=1, max_length=16)
    entity_id: str = Field(min_length=1, max_length=128)


@app.get("/health")
def health():
    db_ok = _database_ready()
    artifacts_ok = (cfg.PROCESSED_DIR / "recommendations.json").is_file()
    return {
        "status": "ok" if (db_ok and artifacts_ok) else "degraded",
        "database_connected": db_ok,
        "analytics_artifacts_present": artifacts_ok,
    }


@app.get("/kpis")
def kpis():
    try:
        conn = get_connection()
        try:
            total_orders = pd.read_sql("SELECT COUNT(*) c FROM fact_orders", conn).c[0]
            otif = pd.read_sql(
                "SELECT AVG(CASE WHEN is_late=0 THEN 1.0 ELSE 0.0 END) v FROM fact_orders", conn
            ).v[0]
            fill_rate = pd.read_sql(
                "SELECT AVG(CASE WHEN LOWER(TRIM(order_status))='fulfilled' THEN 1.0 ELSE 0.0 END) v FROM fact_orders",
                conn,
            ).v[0]
            stockout_rate = pd.read_sql(
                "SELECT AVG(CASE WHEN LOWER(TRIM(order_status))='stockout' THEN 1.0 ELSE 0.0 END) v FROM fact_orders",
                conn,
            ).v[0]
            revenue = pd.read_sql("SELECT SUM(revenue) v FROM fact_orders", conn).v[0]
            avg_lead_time = pd.read_sql(
                "SELECT AVG(avg_lead_time_days) v FROM fact_supplier_performance", conn
            ).v[0]
        finally:
            conn.close()
    except Exception as exc:
        raise HTTPException(status_code=503, detail="KPI data is unavailable; check the database and rerun the pipeline.") from exc

    impact_path = cfg.PROCESSED_DIR / "business_impact_summary.json"
    revenue_at_risk = None
    if impact_path.is_file():
        try:
            revenue_at_risk = json.loads(impact_path.read_text(encoding="utf-8"))[
                "total_estimated_annual_risk_exposure"
            ]
        except (OSError, json.JSONDecodeError, KeyError):
            revenue_at_risk = None

    forecast_metrics = {}
    fc_path = cfg.PROCESSED_DIR / "forecast_model_comparison.csv"
    if fc_path.is_file():
        try:
            fc = pd.read_csv(fc_path)
            gbm_row = fc[fc.model == "LightGBM"]
            if len(gbm_row):
                forecast_metrics = {"forecast_wape_pct": float(gbm_row["WAPE_%"].values[0])}
        except (OSError, ValueError, KeyError, pd.errors.ParserError):
            forecast_metrics = {}

    return {
        "total_orders": int(total_orders),
        "otif_rate": round(float(otif), 4),
        "fill_rate": round(float(fill_rate), 4),
        "stockout_rate": round(float(stockout_rate), 4),
        "total_revenue_simulated": round(float(revenue), 0),
        "avg_supplier_lead_time_days": round(float(avg_lead_time), 1),
        "estimated_annual_revenue_at_risk": revenue_at_risk,
        **forecast_metrics,
    }


@app.get("/suppliers/risk")
def suppliers_risk(
    band: str | None = Query(None, max_length=16, description="Filter by risk band: Low/Moderate/High/Critical")
):
    data = _load_json("unified_supplier_risk.json")
    if band:
        data = [d for d in data if d["risk_band"].lower() == band.strip().lower()]
    return {"count": len(data), "suppliers": sorted(data, key=lambda r: -r["risk_score"])}


@app.get("/inventory/risk")
def inventory_risk(band: str | None = Query(None, max_length=16)):
    data = _load_json("unified_sku_risk.json")
    if band:
        data = [d for d in data if d["risk_band"].lower() == band.strip().lower()]
    return {
        "count": len(data),
        "items": sorted(data, key=lambda r: -r["stockout_probability"])[:200],
    }


@app.get("/forecast")
def forecast(
    product_id: int | None = Query(None, ge=1),
    warehouse_id: int | None = Query(None, ge=1),
):
    path = cfg.PROCESSED_DIR / "forecast_actual_vs_predicted.csv"
    if not path.is_file():
        raise HTTPException(status_code=503, detail="Forecast not available -- run the forecasting pipeline first.")
    try:
        df = pd.read_csv(path)
    except (OSError, pd.errors.ParserError) as exc:
        raise HTTPException(status_code=503, detail="Forecast artifact is unreadable; rerun the pipeline.") from exc
    if product_id is not None:
        df = df[df.product_id == product_id]
    if warehouse_id is not None:
        df = df[df.warehouse_id == warehouse_id]
    return {"count": len(df), "rows": df.tail(200).to_dict(orient="records")}


@app.get("/anomalies")
def anomalies(limit: int = Query(50, ge=1, le=500)):
    path = cfg.PROCESSED_DIR / "anomalies_detected.csv"
    if not path.is_file():
        raise HTTPException(status_code=503, detail="Anomaly detection not available -- run the pipeline first.")
    try:
        df = pd.read_csv(path)
    except (OSError, pd.errors.ParserError) as exc:
        raise HTTPException(status_code=503, detail="Anomaly artifact is unreadable; rerun the pipeline.") from exc
    return {"count": len(df), "rows": df.tail(limit).to_dict(orient="records")}


@app.get("/recommendations")
def recommendations(urgency: str | None = Query(None, max_length=16)):
    data = _load_json("recommendations.json")
    if urgency:
        data = [d for d in data if d["urgency"].lower() == urgency.strip().lower()]
    return {"count": len(data), "recommendations": data}


@app.post("/ask")
def ask_endpoint(req: AskRequest):
    return ai_ask(req.question)


@app.post("/analyze")
def analyze_endpoint(req: AnalyzeRequest):
    entity_type = req.entity_type.strip().lower()
    entity_id = req.entity_id.strip()
    if entity_type == "sku":
        data = _load_json("unified_sku_risk.json")
        matches = [d for d in data if d["sku"] == entity_id]
    elif entity_type == "supplier":
        data = _load_json("unified_supplier_risk.json")
        matches = [d for d in data if d["supplier_name"] == entity_id]
    else:
        raise HTTPException(status_code=400, detail="entity_type must be 'sku' or 'supplier'")
    if not entity_id:
        raise HTTPException(status_code=422, detail="entity_id must contain non-whitespace text")
    if not matches:
        raise HTTPException(status_code=404, detail=f"No entity found for {entity_type}={entity_id}")
    return matches[0]


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
