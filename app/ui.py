"""Shared visual system and navigation for SupplyIQ's Streamlit workspace."""
from __future__ import annotations

import streamlit as st

PAGES = [
    ("Overview", "Home.py", ":material/dashboard:"),
    ("Risk monitor", "pages/1_Risk_Monitoring.py", ":material/monitoring:"),
    ("Suppliers", "pages/2_Supplier_Ranking.py", ":material/factory:"),
    ("Inventory", "pages/3_Inventory_Risk.py", ":material/inventory_2:"),
    ("Forecast", "pages/4_Forecast.py", ":material/query_stats:"),
    ("AI analyst", "pages/5_AI_Analyst.py", ":material/psychology:"),
    ("Actions", "pages/6_Recommendations.py", ":material/task_alt:"),
]


def render_chrome(active: str) -> None:
    """Render consistent styling, workspace identity and cross-page navigation."""
    st.markdown(
        """
        <style>
        :root { color-scheme: dark; scroll-behavior:smooth; }
        .stApp { background: radial-gradient(ellipse at 12% 0%, rgba(36,89,142,.28) 0%, transparent 34%), radial-gradient(ellipse at 90% 12%, rgba(22,129,123,.16) 0%, transparent 28%), linear-gradient(135deg,#080e18 0%,#0b1422 52%,#09111c 100%); color: #e8eef7; }
        [data-testid="stHeader"] { background: rgba(8,14,24,.82); }
        [data-testid="stSidebar"] { display:none; }
        [data-testid="stSidebarNav"] { display: none; }
        .block-container { max-width: 1760px; width: calc(100% - 3rem); padding-top: 1.2rem; padding-bottom: 3rem; }
        @keyframes siq-enter { from {opacity:0; transform:translateY(10px)} to {opacity:1; transform:translateY(0)} }\n        .block-container { animation:siq-enter .55s ease-out both; }\n        h1, h2, h3 { letter-spacing: -.035em; color: #f2f6fc; }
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
        .siq-brand { display:flex; justify-content:space-between; align-items:center; gap:16px; padding:17px 20px; margin-bottom:12px; border:1px solid #2a3d57; border-radius:16px; background:linear-gradient(110deg,#14253b 0%,#101b2c 62%,#132b3d 100%); box-shadow:0 18px 50px rgba(0,0,0,.22), inset 0 1px 0 rgba(255,255,255,.04); backdrop-filter:blur(14px); }
        .siq-brand-name { font-size:1.24rem; font-weight:850; letter-spacing:-.05em; color:#f7faff; }
        .siq-brand-name span { color:#73b4ff; }
        .siq-brand-sub { font-size:.72rem; color:#9eb1c8; margin-top:3px; letter-spacing:.04em; }
        .siq-status { white-space:nowrap; border:1px solid #2d5a57; background:#102e2d; padding:7px 11px; border-radius:30px; color:#84e1c6; font-size:.68rem; font-weight:750; letter-spacing:.09em; }
        .siq-footer { display:flex; justify-content:space-between; gap:16px; flex-wrap:wrap; border-top:1px solid #2a3b53; margin-top:38px; padding:18px 2px 0; color:#8296ae; font-size:.72rem; }
        .siq-kicker { color:#76b7ff; font-size:.7rem; font-weight:800; text-transform:uppercase; letter-spacing:.16em; }
        .siq-hero { position:relative; overflow:hidden; isolation:isolate; padding:clamp(1.5rem,4vw,3.4rem); margin:.65rem 0 1rem; min-height:255px; display:flex; flex-direction:column; justify-content:center; border:1px solid #345276; border-radius:22px; background-image:linear-gradient(90deg,rgba(5,13,25,.97) 0%,rgba(5,15,29,.84) 48%,rgba(5,16,30,.28) 100%),url('https://images.unsplash.com/photo-1586528116311-ad8dd3c8310d?auto=format&fit=crop&w=2000&q=85'); background-size:cover; background-position:center 48%; box-shadow:0 24px 65px rgba(0,0,0,.35),inset 0 1px rgba(255,255,255,.08); }\n        .siq-hero:after { content:''; position:absolute; z-index:-1; right:7%; top:12%; width:180px; height:180px; border:1px solid rgba(122,190,255,.35); border-radius:50%; box-shadow:0 0 0 24px rgba(85,154,255,.06),0 0 65px rgba(67,155,255,.18); }\n        .siq-hero-title { font-size:clamp(1.8rem,3.2vw,2.6rem); line-height:1.1; font-weight:850; letter-spacing:-.055em; color:#f4f8ff; margin:.35rem 0 .55rem; max-width:760px; }
        .siq-hero-copy { color:#a9bad0; font-size:.96rem; max-width:780px; line-height:1.65; }
        [data-testid="stPageLink"] { transition:transform .18s ease, filter .18s ease; }\n        [data-testid="stPageLink"]:hover { transform:translateY(-2px); filter:brightness(1.12); }\n        @media(max-width:700px) { .siq-brand { align-items:flex-start; flex-direction:column; } .block-container { padding-left:1rem; padding-right:1rem; } }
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
    # Do not register a page link to the currently running entrypoint.
    # Streamlit treats the entrypoint itself as a page and can raise
    # StreamlitPageNotFoundError when it is linked from its own chrome.
    visible_pages = [item for item in PAGES if item[0] != active]
    columns = st.columns(len(visible_pages))
    for col, (label, page, icon) in zip(columns, visible_pages):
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
