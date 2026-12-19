"""Shared responsive dark-purple visual system for SupplyIQ."""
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
    """Render the shared brand, responsive navigation and visual theme."""
    st.markdown(
        """
        <style>
        :root { color-scheme: dark; }
        .stApp, [data-testid="stAppViewContainer"] {
            background:
                radial-gradient(ellipse at 8% 0%, rgba(111, 70, 190, .16), transparent 34%),
                radial-gradient(ellipse at 92% 12%, rgba(91, 64, 160, .10), transparent 30%),
                #09090d;
            color: #f4f0fb;
        }
        [data-testid="stHeader"] { background: rgba(9,9,13,.86); }
        [data-testid="stSidebar"] {
            background: #101015;
            border-right: 1px solid #27232f;
        }
        
        [data-testid="stSidebarNav"] { display: none; }
[data-testid="stSidebarNav"] { padding-top: .35rem; }
        [data-testid="stSidebarNav"] a {
            border-radius: 10px;
            margin: 2px 7px;
            color: #bdb5cb;
        }
        [data-testid="stSidebarNav"] a:hover {
            background: #211a2e;
            color: #ffffff;
        }
        .block-container {
            max-width: 1580px;
            padding-top: 1.15rem;
            padding-bottom: 2.8rem;
            padding-left: clamp(1rem, 2.4vw, 2.2rem);
            padding-right: clamp(1rem, 2.4vw, 2.2rem);
        }
        h1, h2, h3 {
            color: #f7f3ff;
            letter-spacing: -.035em;
        }
        p, label, .stCaption { color: #aaa2b7; }
        [data-testid="stMetric"] {
            background: linear-gradient(145deg, #191720, #111116);
            border: 1px solid #302a3b;
            border-radius: 16px;
            padding: 17px 18px;
            min-height: 112px;
            box-shadow: 0 8px 24px rgba(0,0,0,.14);
        }
        [data-testid="stMetricLabel"] { color: #aaa2b7; font-size: .78rem; }
        [data-testid="stMetricValue"] {
            color: #fbf9ff;
            font-weight: 760;
            letter-spacing: -.045em;
        }
        [data-testid="stMetricDelta"] { font-size: .73rem; }
        [data-testid="stVerticalBlockBorderWrapper"] {
            border-color: #302a3b !important;
            border-radius: 16px !important;
            background: rgba(20,18,25,.72);
        }
        [data-testid="stDataFrame"], [data-testid="stTable"] {
            border: 1px solid #302a3b;
            border-radius: 12px;
            overflow: hidden;
        }
        .stButton > button, .stDownloadButton > button {
            border-radius: 10px;
            border: 1px solid #564071;
            background: #241b32;
            color: #f4edff;
            font-weight: 650;
        }
        .stButton > button:hover, .stDownloadButton > button:hover {
            border-color: #a98aff;
            background: #322342;
            color: #ffffff;
        }
        [data-testid="stTabs"] button { font-weight: 650; }
        .siq-brand {
            display:flex;
            justify-content:space-between;
            align-items:center;
            gap:16px;
            padding:16px 20px;
            margin-bottom:20px;
            border:1px solid #30273d;
            border-radius:17px;
            background:linear-gradient(110deg, #1c1725 0%, #121117 60%, #21172d 100%);
            box-shadow:0 14px 34px rgba(0,0,0,.22);
        }
        .siq-brand-lockup { display:flex; align-items:center; gap:12px; min-width:0; }
        .siq-mark {
            display:grid; place-items:center;
            width:39px; height:39px; flex:0 0 39px;
            border-radius:12px;
            background:linear-gradient(145deg,#b38cff,#7445d4);
            color:#fff; font-weight:900; font-size:1rem;
            box-shadow:0 5px 18px rgba(139,91,230,.28);
        }
        .siq-brand-name { font-size:1.18rem; font-weight:850; letter-spacing:-.05em; color:#fff; }
        .siq-brand-name span { color:#ad8aff; }
        .siq-brand-sub { font-size:.68rem; color:#a69bb5; margin-top:2px; letter-spacing:.09em; }
        .siq-status {
            white-space:nowrap;
            border:1px solid #54406e;
            background:#241c30;
            padding:7px 11px;
            border-radius:30px;
            color:#cbb6ff;
            font-size:.66rem;
            font-weight:750;
            letter-spacing:.07em;
        }
        .siq-active {
            color:#b99aff;
            font-size:.68rem;
            font-weight:800;
            letter-spacing:.13em;
            text-transform:uppercase;
            margin:0 0 8px;
        }
        .siq-footer {
            display:flex; justify-content:space-between; gap:12px; flex-wrap:wrap;
            border-top:1px solid #2b2633;
            margin-top:38px; padding:17px 2px 0;
            color:#82798f; font-size:.7rem;
        }
        .siq-footer a { color:#b99aff; text-decoration:none; }
        .siq-kicker {
            color:#b99aff; font-size:.69rem; font-weight:800;
            text-transform:uppercase; letter-spacing:.16em;
        }
        .siq-hero-title {
            font-size:clamp(1.85rem,3.5vw,2.8rem);
            line-height:1.08; font-weight:850; letter-spacing:-.055em;
            color:#f7f3ff; margin:.38rem 0 .65rem;
        }
        .siq-hero-copy {
            color:#aaa2b7; font-size:.93rem; max-width:800px; line-height:1.65;
        }
        .siq-section-note { color:#8f879c; font-size:.78rem; margin-top:-.4rem; }
        @media(max-width:760px) {
            .siq-brand { align-items:flex-start; flex-direction:column; padding:14px 15px; }
            .siq-status { white-space:normal; }
            .block-container { padding-top:.8rem; }
            [data-testid="stMetric"] { min-height:96px; padding:13px 14px; }
        }
        @media(prefers-reduced-motion:reduce) {
            *, *::before, *::after { scroll-behavior:auto !important; transition:none !important; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    with st.sidebar:
        st.markdown(
            """
            <div style="padding:7px 4px 14px">
              <div style="font-size:1.13rem;font-weight:900;letter-spacing:-.04em;color:#fff">
                SUPPLY<span style="color:#b494ff">IQ</span>
              </div>
              <div style="font-size:.63rem;color:#93899f;letter-spacing:.1em;margin-top:3px">
                SUPPLY CHAIN INTELLIGENCE
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.caption("WORKSPACE NAVIGATION")
        for label, page, icon in PAGES:
            st.page_link(page, label=label, icon=icon, width="stretch")
        st.markdown("---")
        st.caption("Demo workspace · synthetic business data")

    st.markdown(
        f"""
        <div class="siq-brand">
          <div class="siq-brand-lockup">
            <div class="siq-mark">S</div>
            <div>
              <div class="siq-brand-name">Supply<span>IQ</span></div>
              <div class="siq-brand-sub">SUPPLY CHAIN RISK & DECISION INTELLIGENCE</div>
            </div>
          </div>
          <div class="siq-status">● SIMULATED DATA · PORTFOLIO DEMO</div>
        </div>
        <div class="siq-active">{active}</div>
        """,
        unsafe_allow_html=True,
    )


def render_footer() -> None:
    st.markdown(
        """
        <div class="siq-footer">
          <span><b>SupplyIQ</b> · Decision intelligence workspace · Synthetic demonstration data</span>
          <span>Python · SQL · ML · FastAPI · Streamlit</span>
          <span><a href="https://github.com/ayazcse/SupplyIQ" target="_blank">View source on GitHub ↗</a></span>
        </div>
        """,
        unsafe_allow_html=True,
    )
