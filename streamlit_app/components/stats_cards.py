"""Statistics and metrics card components."""

import streamlit as st
from streamlit_app.utils.api_client import get_client


def show_stats_cards():
    """Display statistics cards."""
    client = get_client(st.session_state.get("token"))

    col1, col2, col3 = st.columns(3)

    # Get pantry count
    with col1:
        result = client.get_pantry()
        if result["success"]:
            pantry_count = len(result["data"])
            st.metric("Pantry Items", pantry_count)
        else:
            st.metric("Pantry Items", "—")

    # Get profile info
    with col2:
        result = client.get_profile()
        if result["success"]:
            profile = result["data"]
            calorie_target = (
                (profile.get("breakfast_calories") or 0) +
                (profile.get("lunch_calories") or 0) +
                (profile.get("dinner_calories") or 0)
            )
            if calorie_target > 0:
                st.metric("Daily Calorie Target", f"{int(calorie_target)} kcal")
            else:
                st.metric("Daily Calorie Target", "Not set")
        else:
            st.metric("Daily Calorie Target", "—")

    # Get meal plan count
    with col3:
        result = client.get_plan_history(limit=100)
        if result["success"]:
            plan_count = len(result["data"])
            st.metric("Meal Plans Created", plan_count)
        else:
            st.metric("Meal Plans Created", "—")


def show_recent_plans():
    """Display recent meal plans."""
    client = get_client(st.session_state.get("token"))

    st.subheader("📅 Recent Meal Plans")

    result = client.get_plan_history(limit=3)

    if result["success"] and result["data"]:
        for plan in result["data"]:
            # Handle case where plan might be a string or dict
            if isinstance(plan, str):
                st.warning(f"Unexpected plan format: {plan}")
                continue

            with st.expander(
                f"📋 {plan.get('mode', 'unknown').upper()} - "
                f"{plan.get('days', 1)} day(s) - {plan.get('created_at', 'N/A')}"
            ):
                col1, col2, col3, col4 = st.columns(4)

                with col1:
                    st.metric("Mode", plan.get("mode", "—").upper())

                with col2:
                    st.metric("Days", plan.get("days", "—"))

                with col3:
                    calorie_mae = plan.get("calorie_mae")
                    if calorie_mae is not None:
                        st.metric("Calorie MAE", f"{calorie_mae:.1f} kcal")
                    else:
                        st.metric("Calorie MAE", "—")

                with col4:
                    util = plan.get("pantry_utilization")
                    if util is not None:
                        st.metric("Pantry Util", f"{util:.1f}%")
                    else:
                        st.metric("Pantry Util", "—")
    else:
        st.info("No meal plans yet. Create one to get started!")
