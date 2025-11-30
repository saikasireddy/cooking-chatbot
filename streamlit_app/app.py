"""
Main Streamlit application - Chat-based meal planning interface.
Simplified for easy user interaction through conversation.
"""

# Fix Python path to include parent directory
import sys
import os
_app_dir = os.path.dirname(os.path.abspath(__file__))
_parent_dir = os.path.dirname(_app_dir)
if _parent_dir not in sys.path:
    sys.path.insert(0, _parent_dir)

# Suppress harmless async event loop errors on Python 3.13
try:
    from streamlit_app.runtime_config import suppress_event_loop_error
    suppress_event_loop_error()
except ImportError:
    pass

import streamlit as st
from streamlit_app.utils.auth import init_session_state, is_authenticated, clear_session
from streamlit_app.components.auth_forms import show_login_form, show_register_form


# Page config
st.set_page_config(
    page_title="🍳 Cooking Chatbot",
    page_icon="🍳",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
init_session_state()


def show_login_page():
    """Show login/register interface."""
    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        st.title("🍳 Cooking Chatbot")
        st.write("**Your personal meal planning assistant**")
        st.divider()

        tab1, tab2 = st.tabs(["Login", "Register"])

        with tab1:
            show_login_form()

        with tab2:
            show_register_form()


def show_authenticated_layout():
    """Show user info and settings in sidebar."""
    from streamlit_app.utils import get_client

    # Sidebar with user info
    with st.sidebar:
        st.header("🍳 Cooking Chatbot")
        st.write(f"**Welcome, {st.session_state.user_name}!**")
        st.write(f"*{st.session_state.user_email}*")
        st.divider()

        # Logout
        if st.button("🚪 Logout", width='stretch'):
            clear_session()
            st.success("Logged out successfully")
            st.rerun()


def main():
    """Main app logic."""
    if is_authenticated():
        show_authenticated_layout()
        st.title("🍳 Cooking Chatbot")
        st.write(
            """
            Welcome to your personal meal planning assistant!

            **Get started:**
            - 🏠 Go to **Home** for quick actions and statistics
            - 💬 Go to **Chat** to plan meals conversationally
            - 👤 Go to **Profile** to set your dietary preferences
            - 🥘 Go to **Pantry** to manage your ingredients
            - 📊 Go to **History** to see your past meal plans
            """
        )
    else:
        show_login_page()


if __name__ == "__main__":
    main()
