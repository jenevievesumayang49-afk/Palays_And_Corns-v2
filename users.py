import streamlit as st
import pandas as pd
from auth import get_all_users, create_user, delete_user, update_password
from database import get_setting, update_setting


def render_admin_accounts():
    st.title("👥 Admin Accounts Management")
    st.caption("Manage system administrator credentials and role permissions.")

    users = get_all_users()
    st.subheader("Registered Administrators")
    st.dataframe(pd.DataFrame(users), use_container_width=True, hide_index=True)

    col1, col2 = st.columns(2)
    with col1:
        with st.form("create_admin_form"):
            st.subheader("➕ Add New Administrator")
            new_user = st.text_input("Username")
            new_name = st.text_input("Full Name")
            new_role = st.selectbox("Role", ["Super Admin", "Data Analyst", "Inventory Manager"])
            new_pass = st.text_input("Password", type="password")
            if st.form_submit_button("Create Account", type="primary"):
                ok, msg = create_user(new_user, new_name, new_role, new_pass)
                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)

    with col2:
        with st.form("change_pass_form"):
            st.subheader("🔑 Update Your Password")
            current_user = st.session_state.get("user", {})
            st.write(f"Logged in as: **{current_user.get('username', '')}**")
            pw1 = st.text_input("New Password", type="password")
            pw2 = st.text_input("Confirm New Password", type="password")
            if st.form_submit_button("Update Password"):
                if pw1 != pw2:
                    st.error("Passwords do not match.")
                else:
                    ok, msg = update_password(current_user["id"], pw1)
                    if ok:
                        st.success(msg)
                    else:
                        st.error(msg)

        st.subheader("🗑️ Remove Administrator")
        user_map = {f"{u['username']} ({u['role']})": u["id"] for u in users}
        sel_label = st.selectbox("Select Account", list(user_map.keys()))
        if st.button("Remove Selected Account"):
            ok, msg = delete_user(user_map[sel_label])
            if ok:
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)


def render_system_settings():
    st.title("⚙️ System Settings")
    st.caption("Configure application thresholds, machine learning parameters, and display options.")

    with st.form("settings_form"):
        sys_name = st.text_input("Application Title", value=get_setting("system_name", "PALAYS & CORNS Management System"))
        threshold = st.number_input(
            "Low Stock Alert Threshold (Metric Tons)",
            min_value=0.5,
            max_value=500.0,
            value=float(get_setting("low_stock_threshold_mt", "10.0")),
            step=0.5,
        )
        test_split = st.slider(
            "ML Test Split Ratio",
            min_value=0.1,
            max_value=0.4,
            value=float(get_setting("test_split_ratio", "0.2")),
            step=0.05,
        )
        rand_state = st.number_input(
            "ML Random Seed",
            min_value=0,
            max_value=9999,
            value=int(get_setting("random_state", "42")),
            step=1,
        )

        if st.form_submit_button("Save System Settings", type="primary"):
            update_setting("system_name", sys_name)
            update_setting("low_stock_threshold_mt", str(threshold))
            update_setting("test_split_ratio", str(test_split))
            update_setting("random_state", str(rand_state))
            st.success("System settings saved successfully!")
