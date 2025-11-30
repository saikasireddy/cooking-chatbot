"""Profile management page."""

import streamlit as st
from streamlit_app.utils import get_client, require_auth, show_success_message, show_error_message


def show_profile():
    """Show profile management page."""
    require_auth()

    st.title("👤 Profile")

    client = get_client(st.session_state.token)

    # Get current profile
    result = client.get_profile()

    if not result["success"]:
        st.error(f"Failed to load profile: {result.get('error', {}).get('detail', 'Unknown error')}")
        return

    profile = result["data"]

    # Tabs for different sections
    tab1, tab2, tab3, tab4 = st.tabs(["Basic Info", "Biometrics", "Goals", "Preferences"])

    with tab1:
        st.subheader("Basic Information")
        st.write(f"**Name:** {st.session_state.user_name}")
        st.write(f"**Email:** {st.session_state.user_email}")
        if profile.get("created_at"):
            st.write(f"**Member Since:** {profile.get('created_at')}")

    with tab2:
        st.subheader("Biometric Data")

        col1, col2 = st.columns(2)

        with col1:
            age = st.number_input(
                "Age (years)",
                min_value=0,
                max_value=150,
                value=int(profile.get("age") or 30),
                step=1
            )

            height = st.number_input(
                "Height (cm)",
                min_value=0,
                max_value=300,
                value=int(profile.get("height_cm") or 170),
                step=1
            )

        with col2:
            sex = st.selectbox(
                "Sex",
                options=["M", "F", "Other"],
                index=["M", "F", "Other"].index(profile.get("sex") or "M")
                if profile.get("sex") in ["M", "F", "Other"]
                else 0
            )

            weight = st.number_input(
                "Weight (kg)",
                min_value=0.0,
                max_value=500.0,
                value=float(profile.get("weight_kg") or 70),
                step=0.1
            )

    with tab3:
        st.subheader("Activity & Goals")

        col1, col2 = st.columns(2)

        with col1:
            activity = st.selectbox(
                "Activity Level",
                options=["low", "moderate", "high"],
                index=["low", "moderate", "high"].index(profile.get("activity_level") or "moderate")
                if profile.get("activity_level") in ["low", "moderate", "high"]
                else 1,
                format_func=lambda x: {"low": "Low (Sedentary)", "moderate": "Moderate (Regular exercise)", "high": "High (Very active)"}[x]
            )

            goal = st.selectbox(
                "Goal",
                options=["lose", "maintain", "gain"],
                index=["lose", "maintain", "gain"].index(profile.get("goal") or "maintain")
                if profile.get("goal") in ["lose", "maintain", "gain"]
                else 1,
                format_func=lambda x: {"lose": "Lose weight", "maintain": "Maintain weight", "gain": "Gain weight"}[x]
            )

        with col2:
            diet_type = st.selectbox(
                "Diet Type",
                options=["omnivore", "vegetarian", "vegan", "pescatarian"],
                index=["omnivore", "vegetarian", "vegan", "pescatarian"].index(profile.get("diet_type") or "omnivore")
                if profile.get("diet_type") in ["omnivore", "vegetarian", "vegan", "pescatarian"]
                else 0,
                format_func=lambda x: x.capitalize()
            )

        # Auto-calculate targets button
        st.divider()
        st.subheader("Calorie Targets")

        col1, col2 = st.columns([3, 1])

        with col1:
            st.write("Let us calculate your daily calorie targets based on your biometric data and activity level.")

        with col2:
            if st.button("🧮 Calculate", width='stretch'):
                with st.spinner("Calculating..."):
                    result = client.calculate_targets(
                        age=age,
                        sex=sex,
                        height_cm=height,
                        weight_kg=weight,
                        activity_level=activity,
                        goal=goal
                    )

                if result["success"]:
                    targets = result["data"]
                    st.session_state.calculated_targets = targets
                    st.success("✓ Targets calculated!")
                    st.info(f"**Breakfast:** {targets['breakfast_calories']} kcal")
                    st.info(f"**Lunch:** {targets['lunch_calories']} kcal")
                    st.info(f"**Dinner:** {targets['dinner_calories']} kcal")
                else:
                    st.error(f"Failed to calculate: {result.get('error', {}).get('detail')}")

        # Manual target input
        col1, col2, col3 = st.columns(3)

        with col1:
            breakfast = st.number_input(
                "Breakfast Target (kcal)",
                min_value=0,
                max_value=3000,
                value=int(st.session_state.get("calculated_targets", {}).get("breakfast_calories") or
                      profile.get("breakfast_calories") or 400),
                step=50
            )

        with col2:
            lunch = st.number_input(
                "Lunch Target (kcal)",
                min_value=0,
                max_value=3000,
                value=int(st.session_state.get("calculated_targets", {}).get("lunch_calories") or
                      profile.get("lunch_calories") or 600),
                step=50
            )

        with col3:
            dinner = st.number_input(
                "Dinner Target (kcal)",
                min_value=0,
                max_value=3000,
                value=int(st.session_state.get("calculated_targets", {}).get("dinner_calories") or
                      profile.get("dinner_calories") or 700),
                step=50
            )

    with tab4:
        st.subheader("Dietary Preferences & Restrictions")

        col1, col2 = st.columns(2)

        with col1:
            allergies = st.text_area(
                "Allergies (comma-separated)",
                value=profile.get("allergies") or "",
                placeholder="e.g., peanuts, shellfish, dairy"
            )

            excluded = st.text_area(
                "Excluded Ingredients (comma-separated)",
                value=profile.get("excluded_ingredients") or "",
                placeholder="e.g., onions, garlic, spicy foods"
            )

        with col2:
            cuisines = st.text_area(
                "Cuisine Preferences (comma-separated)",
                value=profile.get("cuisine_preferences") or "",
                placeholder="e.g., Italian, Asian, Mediterranean"
            )

            max_prep = st.number_input(
                "Max Prep Time (minutes)",
                min_value=0,
                max_value=300,
                value=profile.get("max_prep_time_min") or 60,
                step=5
            )

            budget = st.number_input(
                "Weekly Budget (USD)",
                min_value=0.0,
                max_value=1000.0,
                value=float(profile.get("budget_per_week_usd") or 50),
                step=5.0
            )

    # Save button
    st.divider()

    col1, col2 = st.columns([2, 1])

    with col2:
        if st.button("💾 Save Profile", width='stretch'):
            profile_data = {
                "age": age,
                "sex": sex,
                "height_cm": height,
                "weight_kg": weight,
                "activity_level": activity,
                "goal": goal,
                "diet_type": diet_type,
                "breakfast_calories": breakfast,
                "lunch_calories": lunch,
                "dinner_calories": dinner,
                "allergies": allergies,
                "excluded_ingredients": excluded,
                "cuisine_preferences": cuisines,
                "max_prep_time_min": max_prep,
                "budget_per_week_usd": budget,
            }

            with st.spinner("Saving..."):
                result = client.update_profile(profile_data)

            if result["success"]:
                st.success("✓ Profile saved successfully!")
                st.session_state.calculated_targets = {}
            else:
                st.error(f"Failed to save: {result.get('error', {}).get('detail', 'Unknown error')}")


if __name__ == "__main__":
    show_profile()
