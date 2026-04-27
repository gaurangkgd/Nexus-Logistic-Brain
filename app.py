import streamlit as st

st.set_page_config(
    page_title="Smart Logistics Control Tower",
    page_icon="🚚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Define pages
pages = {
    "Navigation": [
        st.Page("pages/01_dashboard.py", title="Network Health Console", icon="📊", default=True),
        st.Page("pages/02_control_tower.py", title="Risk Command Center", icon="🚨"),
        st.Page("pages/03_hub_intelligence.py", title="Hub Stress Analyzer", icon="🏢"),
        st.Page("pages/04_network_intelligence.py", title="Lane Efficiency Lab", icon="🗺️"),
        st.Page("pages/05_live_simulator.py", title="Predictive Decision Engine", icon="⚙️")
    ]
}

pg = st.navigation(pages)

# Global CSS for Premium Look
st.markdown("""
    <style>
    /* Main Background */
    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background-color: rgba(15, 23, 42, 0.8);
        border-right: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    [data-testid="stSidebarNav"] span {
        font-size: 1.1rem !important;
        font-weight: 500 !important;
    }
    
    /* Card-like containers */
    div.stElementContainer > div > div > div.stMarkdown {
        background: rgba(30, 41, 59, 0.5);
        padding: 20px;
        border-radius: 15px;
        border: 1px solid rgba(255, 255, 255, 0.05);
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
    }
    
    /* Headers */
    h1, h2, h3 {
        color: #f8fafc !important;
        font-family: 'Inter', sans-serif;
        font-weight: 700 !important;
        letter-spacing: -0.02em;
    }
    
    /* Metric Styling */
    [data-testid="stMetric"] {
        background: rgba(59, 130, 246, 0.1);
        padding: 15px;
        border-radius: 12px;
        border-left: 5px solid #3b82f6;
    }
    
    /* Buttons */
    .stButton>button {
        background: linear-gradient(90deg, #3b82f6 0%, #2563eb 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 25px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(59, 130, 246, 0.4);
    }
    </style>
    """, unsafe_allow_html=True)

with st.sidebar:
    st.markdown("<h1 style='text-align: center; color: #3b82f6; margin-bottom: 0px;'>NEXUS</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; opacity: 0.8; font-size: 1.0em; font-weight: 500;'>LOGISTICS INTELLIGENCE BRAIN</p>", unsafe_allow_html=True)
    st.markdown("---")

pg.run()
