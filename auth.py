import streamlit as st
from database import get_connection, hash_password


def authenticate_user(username: str, password: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, username, full_name, role, password_hash FROM users WHERE username = ?",
        (username.strip(),),
    )
    user = cursor.fetchone()
    conn.close()
    if user and user["password_hash"] == hash_password(password):
        return {
            "id": user["id"],
            "username": user["username"],
            "full_name": user["full_name"],
            "role": user["role"],
        }
    return None


def get_all_users():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, full_name, role, created_at FROM users ORDER BY id ASC")
    users = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return users


def create_user(username: str, full_name: str, role: str, password: str) -> tuple[bool, str]:
    if not username or not full_name or not password:
        return False, "All fields are required."
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (username, full_name, role, password_hash) VALUES (?, ?, ?, ?)",
            (username.strip(), full_name.strip(), role, hash_password(password)),
        )
        conn.commit()
        return True, f"Admin account '{username}' created successfully."
    except Exception as e:
        return False, f"Error creating user (username may already exist): {e}"
    finally:
        conn.close()


def delete_user(user_id: int) -> tuple[bool, str]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] <= 1:
        conn.close()
        return False, "Cannot delete the last remaining administrator account."
    cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
    conn.commit()
    conn.close()
    return True, "Administrator account removed."


def update_password(user_id: int, new_password: str) -> tuple[bool, str]:
    if len(new_password) < 4:
        return False, "Password must be at least 4 characters."
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE users SET password_hash = ? WHERE id = ?",
        (hash_password(new_password), user_id),
    )
    conn.commit()
    conn.close()
    return True, "Password updated successfully."


def render_login_screen():
    st.markdown(
        """
        <style>
        .login-header {
            text-align: center;
            padding: 1.5rem 0 0.5rem 0;
        }
        .login-title {
            color: #1B4332;
            font-size: 2.2rem;
            font-weight: 800;
            margin-bottom: 0.2rem;
        }
        .login-sub {
            color: #52796F;
            font-size: 1rem;
            margin-bottom: 1.5rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns([1, 1.4, 1])
    with col2:
        st.markdown(
            """
            <div class="login-header">
                <div class="login-title">🌾 PALAYS & CORNS</div>
                <div class="login-sub">Complete Management & Predictive Analytics System</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.form("login_form", clear_on_submit=False):
            st.subheader("Administrator Sign In")
            username = st.text_input("Username", placeholder="Enter admin username")
            password = st.text_input("Password", type="password", placeholder="Enter password")
            submitted = st.form_submit_button("Sign In", use_container_width=True, type="primary")
            if submitted:
                user = authenticate_user(username, password)
                if user:
                    st.session_state["authenticated"] = True
                    st.session_state["user"] = user
                    st.rerun()
                else:
                    st.error("Invalid username or password.")
        st.info("Default credentials — Username: **admin** | Password: **admin123**")
