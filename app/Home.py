"""
SupplyIQ — Executive overview.
Run with: streamlit run app/Home.py
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
import streamlit as st

from config import config as cfg
from src.ingestion.load_raw import get_connection

st.set_page_config(page_title="SupplyIQ — Network Overview", page_icon="📦", layout="wide")

from app.ui import render_chrome, render_footer

render_chrome("Network overview")


@st.cache_data(ttl=300)
def load_kpis():
    conn = get_connection()
    try:
        total_orders = pd.read_sql("SELECT COUNT(*) c FROM fact_orders", conn).c.iloc[0]
        otif = pd.read_sql(
            "SELECT AVG(CASE WHEN is_late=0 THEN 1.0 ELSE 0.0 END) v FROM fact_orders", conn
        ).v.iloc[0]
        fill_rate = pd.read_sql(
            "SELECT AVG(CASE WHEN LOWER(TRIM(order_status))='fulfilled' THEN 1.0 ELSE 0.0 END) v FROM fact_orders",
            conn,
        ).v.iloc[0]
        stockout_rate = pd.read_sql(
            "SELECT AVG(CASE WHEN LOWER(TRIM(order_status))='stockout' THEN 1.0 ELSE 0.0 END) v FROM fact_orders",
            conn,
        ).v.iloc[0]
        revenue = pd.read_sql("SELECT SUM(revenue) v FROM fact_orders", conn).v.iloc[0]
        avg_lead = pd.read_sql(
            "SELECT AVG(avg_lead_time_days) v FROM fact_supplier_performance", conn
        ).v.iloc[0]
        monthly_risk = pd.read_sql(
            """
            SELECT strftime('%Y-%m', order_date) ym,
                   100.0*SUM(CASE WHEN LOWER(TRIM(order_status))='stockout' OR is_late=1 THEN 1 ELSE 0 END)/COUNT(*) risk_pct
            FROM fact_orders GROUP BY ym ORDER BY ym
            """,
            conn,
        )
        regional = pd.read_sql(
            """
            SELECT r.region_name,
                   100.0*SUM(CASE WHEN LOWER(TRIM(o.order_status))='stockout' THEN 1 ELSE 0 END)/COUNT(*) stockout_pct
            FROM fact_orders o
            JOIN dim_region r ON r.region_id=o.region_id
            GROUP BY r.region_name ORDER BY stockout_pct DESC
            """,
            conn,
        )
    finally:
        conn.close()

    return {
        "total_orders": total_orders,
        "otif": otif,
        "fill_rate": fill_rate,
        "stockout_rate": stockout_rate,
        "revenue": revenue,
        "avg_lead": avg_lead,
        "monthly_risk": monthly_risk,
        "regional": regional,
    }


def load_json(name):
    path = cfg.PROCESSED_DIR / name
    if not path.exists():
        return []
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []


def ensure_demo_data() -> bool:
    """Build ignored local artifacts on first cloud launch; never overwrite a ready dataset."""
    required_outputs = [
        cfg.DB_PATH,
        cfg.PROCESSED_DIR / "recommendations.json",
        cfg.PROCESSED_DIR / "unified_supplier_risk.json",
        cfg.PROCESSED_DIR / "unified_sku_risk.json",
        cfg.PROCESSED_DIR / "forecast_actual_vs_predicted.csv",
        cfg.PROCESSED_DIR / "anomalies_detected.csv",
        cfg.PROCESSED_DIR / "supplier_risk_latest.json",
    ]
    if all(path.is_file() for path in required_outputs):
        return True
    if os.getenv("AUTO_RUN_PIPELINE", "true").strip().lower() not in {"1", "true", "yes"}:
        st.error("Dashboard data is missing. Enable AUTO_RUN_PIPELINE or run scripts/run_pipeline.py.")
        return False

    env = os.environ.copy()
    env.update({
        "LOKY_MAX_CPU_COUNT": "1",
        "OMP_NUM_THREADS": "1",
        "OPENBLAS_NUM_THREADS": "1",
        "MKL_NUM_THREADS": "1",
        "NUMEXPR_NUM_THREADS": "1",
    })
    try:
        with st.spinner("Preparing the simulated supply-chain dataset for this app's first launch. This can take a few minutes..."):
            result = subprocess.run(
                [sys.executable, "scripts/run_pipeline.py", "--skip-tests"],
                cwd=cfg.ROOT_DIR,
                env=env,
                capture_output=True,
                text=True,
                timeout=1200,
                check=False,
            )
    except subprocess.TimeoutExpired:
        st.error("The first-run data pipeline exceeded its 20-minute limit. Check the hosting resources and pipeline logs.")
        return False
    except OSError as exc:
        st.error(f"Could not start the first-run data pipeline: {exc}")
        return False

    if result.returncode != 0:
        st.error("The first-run data pipeline failed. The dashboard has not loaded partial or stale results.")
        details = (result.stderr or result.stdout or "No pipeline output captured.")[-6000:]
        st.code(details)
        return False
    return all(path.is_file() for path in required_outputs)


def safe_pct(value):
    return "—" if pd.isna(value) else f"{float(value):.1%}"


def safe_number(value, digits=0):
    return "—" if pd.isna(value) else f"{float(value):,.{digits}f}"


st.markdown(
    '<div class="siq-kicker">Executive command center</div>'
    '<div class="siq-hero-title">See risk early.<br><span style="color:#b494ff">Make the next move with confidence.</span></div>'
    '<div class="siq-hero-copy">A clear view of order performance, supplier exposure, inventory health and demand signals across the simulated supply network.</div>',
    unsafe_allow_html=True,
)
st.caption("Portfolio demonstration · Dataset and financial impact estimates are synthetic and illustrative.")

if not ensure_demo_data():
    st.stop()

try:
    kpis = load_kpis()
except Exception as exc:
    st.error(f"Unable to load dashboard data: {exc}. Run scripts/run_pipeline.py first.")
    st.stop()

impact_path = cfg.PROCESSED_DIR / "business_impact_summary.json"
try:
    impact = json.loads(impact_path.read_text(encoding="utf-8")) if impact_path.exists() else None
except (OSError, json.JSONDecodeError):
    impact = None

risk_exposure = (
    impact.get("total_estimated_annual_risk_exposure")
    if isinstance(impact, dict)
    else None
)

st.subheader("Network health")
k1, k2, k3, k4 = st.columns(4)
k1.metric("Total orders", safe_number(kpis["total_orders"]))
k2.metric("On-time, in-full", safe_pct(kpis["otif"]), help="Share of orders delivered without a late flag.")
k3.metric("Stockout rate", safe_pct(kpis["stockout_rate"]))
k4.metric(
    "Estimated annual risk exposure",
    f"₹{float(risk_exposure) / 1_000_000:.1f}M" if risk_exposure is not None else "N/A",
    help="Illustrative estimate derived from the synthetic dataset.",
)

m1, m2, m3 = st.columns(3)
m1.metric("Fill rate", safe_pct(kpis["fill_rate"]))
m2.metric("Average supplier lead time", f"{safe_number(kpis['avg_lead'], 1)} days")
m3.metric("Simulated order revenue", f"₹{safe_number(kpis['revenue'] / 1_000_000, 1)}M")

st.divider()
left, right = st.columns([1.7, 1], gap="large")

with left:
    st.subheader("Supply risk over time")
    st.caption("Monthly share of orders affected by stockouts or late delivery.")
    monthly = kpis["monthly_risk"].dropna()
    if not monthly.empty:
        st.area_chart(monthly.set_index("ym")["risk_pct"], color="#A78BFA")
    else:
        st.info("No monthly risk history is available in this pipeline run.")

with right:
    st.subheader("Regional stockout rate")
    st.caption("Regions ranked by stockout share.")
    regional = kpis["regional"].dropna().set_index("region_name")
    if not regional.empty:
        st.bar_chart(regional["stockout_pct"], horizontal=True, color="#8B5CF6")
    else:
        st.info("No regional stockout data is available.")

st.divider()
st.subheader("Priority items")
st.caption("Start with the highest-urgency recommendations and supplier exposures.")

left, right = st.columns(2, gap="large")
with left:
    st.markdown("**Recommended actions**")
    recommendations = load_json("recommendations.json")
    immediate = [r for r in recommendations if r.get("urgency") == "Immediate"][:5]
    if immediate:
        for rec in immediate:
            with st.container(border=True):
                st.markdown(f"**{rec.get('type', 'Operational issue')}** · {rec.get('urgency', 'Review')}")
                st.write(rec.get("issue", ""))
                st.caption(f"Next action: {rec.get('recommended_action', 'Review the supporting evidence.')}")
        st.page_link("app/pages/6_Recommendations.py", label="View all recommendations", icon=":material/arrow_forward:")
    else:
        st.success("No immediate-urgency recommendations in the current pipeline run.")

with right:
    st.markdown("**Highest supplier risk**")
    supplier_risks = load_json("unified_supplier_risk.json")
    top_suppliers = sorted(
        supplier_risks,
        key=lambda row: float(row.get("risk_score", 0) or 0),
        reverse=True,
    )[:5]
    if top_suppliers:
        supplier_df = pd.DataFrame(top_suppliers)
        visible = [c for c in ["supplier_name", "risk_score", "risk_band"] if c in supplier_df.columns]
        if visible:
            st.dataframe(supplier_df[visible], hide_index=True, use_container_width=True)
    else:
        st.info("Supplier risk output is not available. Run the supplier risk stage.")

if impact:
    st.divider()
    st.subheader("Estimated business impact")
    st.caption(impact.get("disclaimer", "Illustrative estimates based on the synthetic simulation."))
    i1, i2, i3 = st.columns(3)
    stockout = impact.get("stockout_impact", {}).get("estimated_annual_lost_margin")
    excess = impact.get("excess_inventory_cost", {}).get("estimated_annual_holding_cost_on_excess")
    expedite = impact.get("expedite_premium_cost", {}).get("estimated_annual_expedite_premium")
    i1.metric("Stockout lost margin / year", f"₹{float(stockout) / 1_000_000:.1f}M" if stockout is not None else "N/A")
    i2.metric("Excess inventory holding / year", f"₹{float(excess) / 1_000_000:.1f}M" if excess is not None else "N/A")
    i3.metric("Expedited shipping premium / year", f"₹{float(expedite) / 1_000_000:.1f}M" if expedite is not None else "N/A")

render_footer()
