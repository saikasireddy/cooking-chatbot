"""Home/Dashboard page."""

import streamlit as st
from streamlit_app.utils import require_auth
from streamlit_app.components.stats_cards import show_stats_cards, show_recent_plans


def show_home():
    """Show home/dashboard page."""
    require_auth()

    st.title("🏠 Home")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader(f"Welcome, {st.session_state.user_name}!")
        st.write(
            "Welcome to your personal meal planning assistant. "
            "Here you can manage your dietary preferences, pantry inventory, and get personalized meal plans."
        )

    with col2:
        st.subheader("Quick Actions")
        if st.button("💬 Create Meal Plan", type="primary", use_container_width=True):
            st.switch_page("pages/chat.py")

        if st.button("👤 Update Profile", use_container_width=True):
            st.switch_page("pages/profile.py")

        if st.button("🥘 Manage Pantry", use_container_width=True):
            st.switch_page("pages/pantry.py")

    st.divider()

    # Statistics
    st.subheader("📊 Your Statistics")
    show_stats_cards()

    st.divider()

    # Recent meal plans
    show_recent_plans()

    st.divider()

    # Tips
    st.subheader("💡 Tips")
    st.write(
        """
        1. **Complete Your Profile** - Set your age, weight, height, and dietary goals for accurate meal planning
        2. **Add Your Pantry** - Tell us what ingredients you have available
        3. **Generate Meal Plans** - Choose a planning mode (greedy, hybrid, or LLM) to get personalized meal suggestions
        4. **Track History** - Review your past meal plans to see what worked best
        """
    )


if __name__ == "__main__":
    show_home()
