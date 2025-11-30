"""Meal display and visualization components."""

import streamlit as st


def show_meal_assignments(assignments):
    """
    Display meal assignments in a formatted way.

    Args:
        assignments: List of meal assignment dictionaries
    """
    if not assignments:
        st.warning("No meals found. The planner couldn't find suitable recipes.")
        return

    # Group by meal
    meals_dict = {}
    for assignment in assignments:
        meal = assignment.get("meal", "")
        if meal not in meals_dict:
            meals_dict[meal] = []
        meals_dict[meal].append(assignment)

    # Display meals
    for meal, meal_assignments in sorted(meals_dict.items()):
        st.write(f"### {meal.capitalize()}")

        # Display recipes
        for assignment in meal_assignments:
            recipe_name = assignment.get("recipe_name", "Unknown")
            portion = assignment.get("portion", 1.0)
            calories = assignment.get("calories", 0)

            # Handle None values
            if recipe_name is None:
                recipe_name = "Unknown Recipe"
            if portion is None:
                portion = 1.0
            if calories is None:
                calories = 0

            col1, col2, col3 = st.columns([2, 1, 1])

            with col1:
                st.write(f"• **{recipe_name}**")

            with col2:
                st.caption(f"Portion: {portion:.0%}")

            with col3:
                st.caption(f"{calories:.0f} kcal")

        st.write("")  # Spacing


def show_metrics_cards(metrics):
    """
    Display meal plan metrics as cards.

    Args:
        metrics: Dictionary of metrics
    """
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        status = metrics.get("status", "unknown").upper()
        st.metric("Status", "✓ OK" if status == "OK" else "✗ " + status)

    with col2:
        st.metric("Mode", metrics.get("mode", "—").upper())

    with col3:
        mae = metrics.get("calorie_mae", 0)
        if mae is None:
            mae_str = "N/A"
        else:
            try:
                mae_str = f"{float(mae):.1f} kcal"
            except (TypeError, ValueError):
                mae_str = "N/A"
        st.metric("Calorie MAE", mae_str)

    with col4:
        util = metrics.get("pantry_utilization", {})
        if isinstance(util, dict):
            util_frac = util.get("utilization_fraction")
            if util_frac is None:
                util_pct = 0
            else:
                util_pct = float(util_frac) * 100
        else:
            util_pct = float(util) * 100 if util else 0
        st.metric("Pantry Utilization", f"{util_pct:.1f}%")


def show_plan_details(plan):
    """
    Display complete meal plan details.

    Args:
        plan: Meal plan dictionary
    """
    # Metrics
    st.subheader("📊 Results")
    show_metrics_cards(plan.get("metrics", {}))

    st.divider()

    # Meal assignments
    st.subheader("🍽️ Your Meal Plan")
    show_meal_assignments(plan.get("plan", []))

    st.divider()

    # Explanation
    explanation = plan.get("explanation", "")
    if explanation:
        st.subheader("📝 Planning Explanation")
        st.write(explanation)
