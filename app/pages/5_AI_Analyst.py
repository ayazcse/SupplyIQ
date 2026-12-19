import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import streamlit as st

from config import config as cfg
from src.llm.ai_analyst import ask

st.set_page_config(page_title="AI Analyst — SupplyIQ", page_icon="🤖", layout="wide")

from app.ui import render_chrome, render_footer
render_chrome("AI analyst")
st.markdown("""
<style>
.siq-ai-hero{position:relative;isolation:isolate;overflow:hidden;min-height:245px;padding:clamp(26px,4vw,48px);margin:10px 0 22px;border:1px solid #355579;border-radius:22px;display:flex;flex-direction:column;justify-content:center;background-image:linear-gradient(90deg,rgba(5,13,25,.97),rgba(5,15,29,.82) 48%,rgba(5,16,30,.22)),url('https://images.unsplash.com/photo-1494412519320-aa613dfb7738?auto=format&fit=crop&w=2000&q=85');background-size:cover;background-position:center 48%;box-shadow:0 24px 65px rgba(0,0,0,.35)}
.siq-ai-hero h1{font-size:clamp(2rem,4vw,3.1rem);letter-spacing:-.055em;color:#f5f8ff;margin:8px 0}
.siq-ai-hero p{max-width:760px;color:#c2d2e5;font-size:1rem}
.siq-ai-tag{font-size:.7rem;letter-spacing:.16em;text-transform:uppercase;color:#82d9ff;font-weight:800}
[data-testid="stChatInput"]{border:1px solid #426184;border-radius:16px;background:#111e31}
[data-testid="stChatMessage"]{border:1px solid #293f5b;border-radius:16px;background:rgba(17,29,46,.72);padding:14px}
</style>
<section class="siq-ai-hero"><div class="siq-ai-tag">Supply chain intelligence · grounded GenAI</div><h1>Ask your supply chain.<br><span style="color:#7fc5ff">Get evidence-backed decisions.</span></h1><p>Investigate supplier exposure, stockout risk, inventory inefficiencies and business impact using your platform's latest analytics.</p></section>
""", unsafe_allow_html=True)

mode = "LLM-backed" if (cfg.LLM_PROVIDER in ("anthropic", "openai", "gemini") and cfg.LLM_API_KEY) else "Local fallback (no API key configured)"
st.caption(f"Grounded on current analytics output · Configured provider: **{mode}**")

if mode.startswith("Local"):
    st.info("No LLM_API_KEY is configured — running in local template mode. The answer structure and grounding "
            "logic are identical; add an API key to LLM_PROVIDER/LLM_API_KEY in .env for natural-language synthesis.")

examples = [
    "Why is supplier risk increasing?",
    "Which SKUs are most likely to stock out?",
    "What caused today's risk increase?",
    "Which supplier should management investigate first?",
    "What are the biggest inventory inefficiencies?",
    "What action should operations take this week?",
    "What is the estimated financial impact of current risks?",
]

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

st.markdown("**Example questions:**")
cols = st.columns(len(examples) // 2 + 1)
for i, ex in enumerate(examples):
    if cols[i % len(cols)].button(ex, key=f"ex_{i}"):
        st.session_state.pending_question = ex

question = st.chat_input("Ask about suppliers, SKUs, inventory, or risk...") or st.session_state.pop("pending_question", None)

if question:
    with st.spinner("Retrieving grounded context and generating answer..."):
        result = ask(question)
    st.session_state.chat_history.append(result)

for r in reversed(st.session_state.chat_history):
    with st.chat_message("user"):
        st.write(r["question"])
    with st.chat_message("assistant"):
        st.markdown(r["answer"])
        st.caption(f"mode: {r['mode']} · matched intents: {', '.join(r['matched_intents'])}")

render_footer()
