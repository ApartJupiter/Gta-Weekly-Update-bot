"""
GTA Online Patch Tracker — Streamlit UI
Run with: streamlit run app.py

Make sure gta_patch_scraper.py is in the same directory.
"""

import os
import streamlit as st
from datetime import datetime
from gta_patch_scraper import get_latest_patch_summary, URL

# ── Page Config ───────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="GTA Online Patch Tracker",
    page_icon="🎮",
    layout="centered",
)

# ── Minimal CSS ───────────────────────────────────────────────────────────────

st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Barlow:wght@400;500;600&display=swap');

  html, body, [class*="css"] {
      font-family: 'Barlow', sans-serif;
  }
  .meta {
      font-size: 0.78rem;
      color: #888;
      margin-bottom: 1.2rem;
  }
  #MainMenu, footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ── Title ─────────────────────────────────────────────────────────────────────

st.title("GTA Online — This Week's Updates")

# ── Auto-fetch on load (cached per session) ───────────────────────────────────

@st.cache_data(show_spinner="Fetching latest patch notes…")
def fetch(api_key: str) -> dict:
    return get_latest_patch_summary(api_key=api_key)

api_key = os.environ.get("GROQ_API_KEY")

if not api_key:
    st.error("GROQ_API_KEY not found in environment. Please set it and restart.")
    st.stop()

try:
    result = fetch(api_key)
except Exception as e:
    st.error(f"Something went wrong: {e}")
    st.stop()

# ── Output ────────────────────────────────────────────────────────────────────

fetched_at = datetime.now().strftime("%d %b %Y · %H:%M")
st.markdown(f'<div class="meta">📡 Source: <a href="{URL}" target="_blank">IGN Wiki</a> &nbsp;·&nbsp; 🕒 {fetched_at}</div>', unsafe_allow_html=True)

st.markdown(result["summary"])

st.divider()

col1, col2 = st.columns([1, 1])
with col1:
    st.download_button(
        label="⬇ Download summary",
        data=result["summary"],
        file_name=f"gta_patch_{datetime.now().strftime('%Y%m%d')}.txt",
        mime="text/plain",
    )
with col2:
    if st.button("🔄 Refresh"):
        st.cache_data.clear()
        st.rerun()