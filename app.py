import os
import streamlit as st
from database import init_db, get_setting
from pages import (
    dashboard,
    dataset_management,
    analytics,
    predictions,
    model_evaluation,
    reports,
    users,
)

st.set_page_config(
    page_title="PALAYS & CORNS | Management & Predictive Analytics",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Initialize SQLite database & seed default records
init_db()

# Default active session user (no login required)
if "user" not in st.session_state or st.session_state["user"] is None:
    st.session_state["user"] = {
        "id": 1,
        "username": "admin",
        "full_name": "System Administrator",
        "role": "Super Admin",
    }

# Sidebar Navigation
logo_path = os.path.join(os.path.dirname(__file__), "assets", "logo.png")
if os.path.exists(logo_path):
    st.sidebar.image(logo_path, use_container_width=True)

st.sidebar.markdown(f"### {get_setting('system_name', 'PALAYS & CORNS')}")
user = st.session_state.get("user", {})
st.sidebar.caption(f"👤 **{user.get('full_name', 'Admin')}** ({user.get('role', 'Admin')})")
st.sidebar.divider()

MENU_OPTIONS = [
    "Dashboard",
    "Admin Accounts",
    "Dataset Management",
    "Data Analytics",
    "ML Predictions",
    "Model Evaluation",
    "Reports",
    "System Settings",
]

selection = st.sidebar.radio("Navigation", MENU_OPTIONS, label_visibility="collapsed")

if selection == "Dashboard":
    dashboard.render()
elif selection == "Admin Accounts":
    users.render_admin_accounts()
elif selection == "Dataset Management":
    dataset_management.render()
elif selection == "Data Analytics":
    analytics.render()
elif selection == "ML Predictions":
    predictions.render()
elif selection == "Model Evaluation":
    model_evaluation.render()
elif selection == "Reports":
    reports.render()
elif selection == "System Settings":
    users.render_system_settings()
