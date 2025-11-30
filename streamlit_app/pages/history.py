"""Meal plan history page."""

import streamlit as st
import pandas as pd
from streamlit_app.utils import get_client, require_auth


def show_history():
    """Show meal plan history page."""
    require_auth()

    st.title("📊 Meal Plan History")

    client = get_client(st.session_state.token)

    # Get history
    with st.spinner("Loading history..."):
        result = client.get_plan_history(limit=50)

    if not result["success"]:
        st.error(f"Failed to load history: {result.get('error', {}).get('detail')}")
        return

    response_data = result["data"]

    # Handle both list format and dict format from API
    if isinstance(response_data, dict):
        plans = response_data.get("plans", [])
    else:
        plans = response_data if isinstance(response_data, list) else []

    if not plans:
        st.info("No meal plans yet. Create one to get started!")
        return

    st.write(f"You have created **{len(plans)}** meal plan(s).")

    st.divider()

    # Display all plans
    for idx, plan in enumerate(plans):
        with st.expander(
            f"📋 {plan.get('mode', 'unknown').upper()} - "
            f"Day(s): {plan.get('days', 1)} - "
            f"Created: {plan.get('created_at', 'N/A')}"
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

            st.divider()

            # Display plan data
            plan_data = plan.get("plan_data", {})

            if plan_data:
                st.write("**Plan Details:**")

                assignments = plan_data.get("assignments", [])

                if assignments:
                    # Group by meal
                    meals_dict = {}
                    for assignment in assignments:
                        meal = assignment.get("meal", "")
                        if meal not in meals_dict:
                            meals_dict[meal] = []
                        meals_dict[meal].append(assignment)

                    for meal, meal_assignments in sorted(meals_dict.items()):
                        st.write(f"**{meal.capitalize()}:**")

                        for assignment in meal_assignments:
                            recipe = assignment.get("recipe_name", "Unknown")
                            portion = assignment.get("portion", 1.0)
                            calories = assignment.get("calories", 0)

                            # Handle None values
                            if portion is None:
                                portion = 1.0
                            if calories is None:
                                calories = 0

                            col1, col2, col3 = st.columns([2, 1, 1])

                            with col1:
                                st.write(f"• {recipe}")

                            with col2:
                                st.caption(f"Portion: {portion:.0%}")

                            with col3:
                                st.caption(f"{calories:.0f} kcal")

                        st.write("")  # Spacing

                else:
                    st.write("No assignments in this plan")

            st.divider()

            # Action buttons
            col1, col2 = st.columns(2)

            with col1:
                if st.button(
                    "🔄 Use This Config",
                    key=f"reuse_{idx}",
                    width='stretch',
                    help="Generate a new plan with the same configuration"
                ):
                    # Navigate to meal plan page and set config
                    st.session_state.reuse_config = {
                        "mode": plan.get("mode", "hybrid"),
                        "days": plan.get("days", 1),
                    }
                    st.info("Config loaded! Go to Meal Plan page to regenerate.")

            with col2:
                if st.button(
                    "📥 View Details",
                    key=f"details_{idx}",
                    width='stretch'
                ):
                    st.write(plan)

    st.divider()

    # Statistics
    st.subheader("📈 Statistics")

    col1, col2, col3 = st.columns(3)

    with col1:
        total_plans = len(plans)
        st.metric("Total Plans", total_plans)

    with col2:
        mode_counts = {}
        for plan in plans:
            mode = plan.get("mode", "unknown")
            mode_counts[mode] = mode_counts.get(mode, 0) + 1

        most_used = max(mode_counts, key=mode_counts.get) if mode_counts else "—"
        st.metric("Most Used Mode", most_used.upper())

    with col3:
        total_days = sum(plan.get("days", 1) for plan in plans)
        st.metric("Total Days Planned", total_days)

    st.divider()

    # Clear history warning
    st.subheader("⚠️ Danger Zone")

    if st.checkbox("I want to delete all meal plan history"):
        st.warning("⚠️ This action cannot be undone. All your meal plan history will be permanently deleted.")
        if st.button("🗑️ Delete All History", type="primary", use_container_width=True):
            with st.spinner("Deleting history..."):
                result = client.delete_plan_history()

            if result["success"]:
                st.success("✅ All meal plan history has been deleted successfully!")
                st.balloons()
                # Refresh the page after a short delay
                import time
                time.sleep(1)
                st.rerun()
            else:
                error_detail = result.get("error", {})
                error_msg = error_detail.get("detail", "Unknown error")
                st.error(f"❌ Failed to delete history: {error_msg}")


if __name__ == "__main__":
    show_history()
