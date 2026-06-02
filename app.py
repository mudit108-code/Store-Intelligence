import streamlit as st

st.set_page_config(
    page_title="Shyam Store Intelligence",
    page_icon="🏪",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for premium look
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@300;400;500;600;700&family=Space+Mono:wght@400;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Sora', sans-serif;
}

/* Dark sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0f1117 0%, #1a1f2e 100%);
    border-right: 1px solid #2d3748;
}

section[data-testid="stSidebar"] * {
    color: #e2e8f0 !important;
}

section[data-testid="stSidebar"] .stRadio > label {
    color: #94a3b8 !important;
    font-size: 0.75rem;
    text-transform: uppercase;
    letter-spacing: 0.1em;
}

/* Main background */
.main {
    background: #f8fafc;
}

/* Metric cards */
div[data-testid="metric-container"] {
    background: white;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 1rem;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05);
}

div[data-testid="metric-container"] label {
    color: #64748b !important;
    font-size: 0.75rem !important;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}

/* Dataframe */
.stDataFrame {
    border-radius: 10px;
    overflow: hidden;
}

/* Buttons */
.stButton > button {
    background: linear-gradient(135deg, #f97316, #ea580c);
    color: white;
    border: none;
    border-radius: 8px;
    font-family: 'Sora', sans-serif;
    font-weight: 600;
    padding: 0.5rem 1.5rem;
    transition: all 0.2s;
}
.stButton > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(249,115,22,0.4);
}

/* Headers */
h1, h2, h3 {
    font-family: 'Sora', sans-serif;
    font-weight: 700;
    color: #0f172a;
}

/* Alert boxes */
.stAlert {
    border-radius: 10px;
}

/* Page title style */
.page-header {
    background: linear-gradient(135deg, #0f172a 0%, #1e3a5f 100%);
    padding: 2rem;
    border-radius: 16px;
    margin-bottom: 2rem;
    color: white;
}

.badge-own {
    background: #10b981;
    color: white;
    padding: 2px 10px;
    border-radius: 20px;
    font-size: 0.7rem;
    font-weight: 700;
}

.badge-competitor {
    background: #f97316;
    color: white;
    padding: 2px 10px;
    border-radius: 20px;
    font-size: 0.7rem;
    font-weight: 700;
}

.insight-card {
    background: white;
    border-left: 4px solid #f97316;
    border-radius: 8px;
    padding: 1rem 1.5rem;
    margin: 0.5rem 0;
    box-shadow: 0 1px 4px rgba(0,0,0,0.06);
}

.positive-insight {
    border-left-color: #10b981;
}

.warning-insight {
    border-left-color: #f59e0b;
}

.critical-insight {
    border-left-color: #ef4444;
}
</style>
""", unsafe_allow_html=True)

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from views import dashboard, price_intel, inventory, feedback, recommendations, settings

# Sidebar navigation
with st.sidebar:
    st.markdown("""
    <div style='padding: 1rem 0 2rem 0; text-align: center;'>
        <div style='font-size: 2.5rem; margin-bottom: 0.5rem;'>🏪</div>
        <div style='font-size: 1rem; font-weight: 700; color: #f97316; letter-spacing: 0.05em;'>SHYAM GENERAL</div>
        <div style='font-size: 0.7rem; color: #64748b; letter-spacing: 0.15em; text-transform: uppercase;'>Store Intelligence</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    pages = {
        "📊 Dashboard": "dashboard",
        "💰 Price Intelligence": "price_intel",
        "📦 Inventory Monitor": "inventory",
        "💬 Customer Feedback": "feedback",
        "🎯 AI Recommendations": "recommendations",
        "⚙️ Settings": "settings",
    }

    if "active_page" not in st.session_state:
        st.session_state.active_page = "dashboard"

    for label, key in pages.items():
        if st.sidebar.button(label, key=f"nav_{key}", use_container_width=True):
            st.session_state.active_page = key

    st.markdown("---")
    st.markdown("""
    <div style='padding: 1rem; background: rgba(249,115,22,0.1); border-radius: 8px; border: 1px solid rgba(249,115,22,0.2);'>
        <div style='font-size: 0.7rem; color: #f97316; font-weight: 700; margin-bottom: 4px;'>STORE HEALTH</div>
        <div style='font-size: 0.8rem; color: #94a3b8;'>Last sync: Just now</div>
        <div style='margin-top: 8px; background: #1a1f2e; border-radius: 4px; height: 6px;'>
            <div style='background: linear-gradient(90deg, #10b981, #34d399); width: 65%; height: 100%; border-radius: 4px;'></div>
        </div>
        <div style='font-size: 0.7rem; color: #64748b; margin-top: 4px;'>Competitive Score: 65/100</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div style='position: fixed; bottom: 1rem; font-size: 0.65rem; color: #4a5568; text-align: center; width: 200px;'>
        Shyam Store Intelligence v1.0<br>Hyderabad, Telangana
    </div>
    """, unsafe_allow_html=True)

# Route pages
page = st.session_state.active_page
if page == "dashboard":
    dashboard.render()
elif page == "price_intel":
    price_intel.render()
elif page == "inventory":
    inventory.render()
elif page == "feedback":
    feedback.render()
elif page == "recommendations":
    recommendations.render()
elif page == "settings":
    settings.render()
