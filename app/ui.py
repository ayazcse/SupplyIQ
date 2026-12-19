"""Shared visual system and navigation for SupplyIQ's Streamlit workspace."""
from __future__ import annotations

import streamlit as st

PAGES = [
    ("Overview", "app/Home.py", ":material/dashboard:"),
    ("Risk monitor", "app/pages/1_Risk_Monitoring.py", ":material/monitoring:"),
    ("Suppliers", "app/pages/2_Supplier_Ranking.py", ":material/factory:"),
    ("Inventory", "app/pages/3_Inventory_Risk.py", ":material/inventory_2:"),
    ("Forecast", "app/pages/4_Forecast.py", ":material/query_stats:"),
    ("AI analyst", "app/pages/5_AI_Analyst.py", ":material/psychology:"),
    ("Actions", "app/pages/6_Recommendations.py", ":material/task_alt:"),
]


def render_chrome(active: str) -> None:
    """Render consistent styling, workspace identity and cross-page navigation."""
    st.markdown(
        """
        <style>
        :root { color-scheme: dark; }
        .stApp { background: radial-gradient(ellipse at 15% 0%, #17253a 0%, #0b1220 42%, #080e18 100%); color: #e8eef7; }
        [data-testid="stHeader"] { background: rgba(8,14,24,.82); }
        [data-testid="stSidebar"] { background: #0d1726; border-right: 1px solid #23334a; }
        [data-testid="stSidebarNav"] { display: none; }
        .block-container { max-width: 1480px; padding-top: 1.45rem; padding-bottom: 2.6rem; }
        h1, h2, h3 { letter-spacing: -.035em; color: #f2f6fc; }
        p, label, .stCaption { color: #aab9cb; }
        [data-testid="stMetric"] { background: linear-gradient(145deg,#15243a,#101b2c); border: 1px solid #2a3b53; padding: 16px 18px; border-radius: 14px; min-height: 118px; }
        [data-testid="stMetricLabel"] { color: #aab9cb; font-size: .78rem; }
        [data-testid="stMetricValue"] { color: #f5f8ff; font-weight: 750; letter-spacing: -.04em; }
        [data-testid="stMetricDelta"] { font-size: .72rem; }
        [data-testid="stDataFrame"], [data-testid="stTable"] { border: 1px solid #293b53; border-radius: 12px; overflow: hidden; }
        [data-testid="stVerticalBlockBorderWrapper"] { border-color: #2a3b53 !important; border-radius: 14px !important; background: rgba(17,29,46,.55); }
        .stButton > button, .stDownloadButton > button { border-radius: 10px; border: 1px solid #38516f; background: #172941; color: #e8eef7; font-weight: 650; }
        .stButton > button:hover, .stDownloadButton > button:hover { border-color: #5b9cff; color: #fff; background: #203a5c; }
        [data-testid="stPageLink"] a { border: 1px solid #2a3b53; border-radius: 10px; background: #111e30; padding: .55rem .65rem; color: #c7d6e8; }
        [data-testid="stPageLink"] a:hover { border-color: #64a5ff; color: #fff; }
        [data-testid="stTabs"] button { font-weight: 650; }
        .siq-brand { display:flex; justify-content:space-between; align-items:center; gap:16px; padding:17px 20px; margin-bottom:12px; border:1px solid #2a3d57; border-radius:16px; background:linear-gradient(110deg,#14253b 0%,#101b2c 62%,#132b3d 100%); box-shadow:0 12px 32px rgba(0,0,0,.18); }
        .siq-brand-name { font-size:1.24rem; font-weight:850; letter-spacing:-.05em; color:#f7faff; }
        .siq-brand-name span { color:#73b4ff; }
        .siq-brand-sub { font-size:.72rem; color:#9eb1c8; margin-top:3px; letter-spacing:.04em; }
        .siq-status { white-space:nowrap; border:1px solid #2d5a57; background:#102e2d; padding:7px 11px; border-radius:30px; color:#84e1c6; font-size:.68rem; font-weight:750; letter-spacing:.09em; }
        .siq-footer { display:flex; justify-content:space-between; gap:16px; flex-wrap:wrap; border-top:1px solid #2a3b53; margin-top:38px; padding:18px 2px 0; color:#8296ae; font-size:.72rem; }
        .siq-kicker { color:#76b7ff; font-size:.7rem; font-weight:800; text-transform:uppercase; letter-spacing:.16em; }
        .siq-hero-title { font-size:clamp(1.8rem,3.2vw,2.6rem); line-height:1.1; font-weight:850; letter-spacing:-.055em; color:#f4f8ff; margin:.35rem 0 .55rem; }
        .siq-hero-copy { color:#a9bad0; font-size:.96rem; max-width:780px; line-height:1.65; }
        @media(max-width:700px) { .siq-brand { align-items:flex-start; flex-direction:column; } .block-container { padding-left:1rem; padding-right:1rem; } }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div class="siq-brand">
          <div>
            <div class="siq-brand-name">SUPPLY<span>IQ</span></div>
            <div class="siq-brand-sub">SUPPLY CHAIN RISK & DECISION INTELLIGENCE</div>
          </div>
          <div class="siq-status">● DEMO ENVIRONMENT · SYNTHETIC DATA</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    columns = st.columns(len(PAGES))
    for col, (label, page, icon) in zip(columns, PAGES):
        with col:
            st.page_link(page, label=label, icon=icon, width="stretch")
    st.markdown("---")


def render_footer() -> None:
    st.markdown(
        """
        <div class="siq-footer">
          <span><b>SupplyIQ</b> · Analytics workspace · Synthetic demonstration data</span>
          <span>Python · SQL · LightGBM · FastAPI · Streamlit</span>
          <span><a href="https://github.com/ayazcse/SupplyIQ" target="_blank">GitHub source ↗</a></span>
        </div>
        """,
        unsafe_allow_html=True,
    )
