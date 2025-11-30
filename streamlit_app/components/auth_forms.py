"""Authentication form components."""

import streamlit as st
from streamlit_app.utils.api_client import get_client
from streamlit_app.config import ERROR_MESSAGES, SUCCESS_MESSAGES


def show_login_form():
    """Show login form."""
    st.subheader("Login")

    email = st.text_input("Email", key="login_email")
    password = st.text_input("Password", type="password", key="login_password")

    if st.button("Login", key="login_button", width='stretch'):
        if not email or not password:
            st.error("Please fill in all fields")
            return

        client = get_client()
        with st.spinner("Logging in..."):
            result = client.login(email, password)

        if result["success"]:
            # Get user info
            user_result = client.get_current_user()
            if user_result["success"]:
                user = user_result["data"]
                st.session_state.authenticated = True
                st.session_state.token = result["data"]["access_token"]
                st.session_state.user_id = user["id"]
                st.session_state.user_email = user["email"]
                st.session_state.user_name = user.get("full_name", email.split("@")[0])
                st.success(SUCCESS_MESSAGES["login"])
                st.rerun()
            else:
                st.error("Login successful but couldn't fetch user info")
        else:
            error = result.get("error", {})
            st.error(f"{ERROR_MESSAGES['login_failed']}\n{error.get('detail', '')}")


def show_register_form():
    """Show registration form."""
    st.subheader("Create Account")

    full_name = st.text_input("Full Name", key="register_name")
    email = st.text_input("Email", key="register_email")
    password = st.text_input("Password", type="password", key="register_password")
    password_confirm = st.text_input("Confirm Password", type="password", key="register_confirm")

    if st.button("Register", key="register_button", width='stretch'):
        if not all([full_name, email, password, password_confirm]):
            st.error("Please fill in all fields")
            return

        if password != password_confirm:
            st.error("Passwords do not match")
            return

        if len(password) < 8:
            st.error("Password must be at least 8 characters")
            return

        client = get_client()
        with st.spinner("Creating account..."):
            result = client.register(email, password, full_name)

        if result["success"]:
            # Auto-login after registration
            login_result = client.login(email, password)
            if login_result["success"]:
                user_result = client.get_current_user()
                if user_result["success"]:
                    user = user_result["data"]
                    st.session_state.authenticated = True
                    st.session_state.token = login_result["data"]["access_token"]
                    st.session_state.user_id = user["id"]
                    st.session_state.user_email = user["email"]
                    st.session_state.user_name = user.get("full_name", full_name)
                    st.success(SUCCESS_MESSAGES["register"])
                    st.rerun()
            else:
                st.error("Account created but couldn't log in. Please log in manually.")
        else:
            error = result.get("error", {})
            st.error(f"{ERROR_MESSAGES['register_failed']}\n{error.get('detail', '')}")
