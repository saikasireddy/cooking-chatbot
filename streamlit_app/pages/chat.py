"""Chat-based meal planning interface."""

import streamlit as st
from streamlit_app.utils import get_client, require_auth


def show_chat():
    """Show simplified chat interface for meal planning."""
    require_auth()

    # Initialize chat history in session state
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    if "user_profile" not in st.session_state:
        st.session_state.user_profile = None
    if "calorie_targets" not in st.session_state:
        st.session_state.calorie_targets = []  # Track calorie targets across conversation

    st.title("💬 Meal Planning Chat")

    client = get_client(st.session_state.token)

    # Load user profile once
    if st.session_state.user_profile is None:
        profile_result = client.get_profile()
        if profile_result["success"]:
            st.session_state.user_profile = profile_result["data"]

    # Welcome message and tips
    if len(st.session_state.chat_history) == 0:
        col1, col2 = st.columns([2, 1])

        with col1:
            st.markdown("""
            ### Welcome! 👋

            I'm your personal meal planning assistant. Just tell me what you want:

            **Examples of what you can ask:**
            - "I want breakfast for 2 people, around 400 calories each"
            - "Plan lunch for 3 days using my pantry"
            - "Suggest a healthy dinner with low carbs"
            - "I need vegetarian meals for the whole week"
            - "What can I make with chicken and tomatoes?"

            The more details you provide, the better suggestions I'll give! 🍳
            """)

        with col2:
            st.info(
                """
                **Pro Tips:**
                - Tell me how many people
                - Mention calorie targets
                - Specify dietary preferences
                - Reference your pantry
                - Ask for variety
                """
            )

    # Display chat history
    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat input
    if user_input := st.chat_input("Ask me about meal plans..."):
        # Add user message to history
        st.session_state.chat_history.append({"role": "user", "content": user_input})

        # Display user message
        with st.chat_message("user"):
            st.markdown(user_input)

        # Generate response
        with st.chat_message("assistant"):
            with st.spinner("🤔 Planning your meals..."):
                try:
                    # Parse user input and generate meal plan
                    response = _process_chat_input(user_input, client, st.session_state.user_profile, st.session_state)

                    st.markdown(response)
                    st.session_state.chat_history.append({"role": "assistant", "content": response})

                except Exception as e:
                    error_msg = f"Sorry, I encountered an error: {str(e)}"
                    st.error(error_msg)
                    st.session_state.chat_history.append({"role": "assistant", "content": error_msg})

    # Clear chat button at bottom
    col1, col2, col3 = st.columns([2, 1, 1])

    with col3:
        if st.button("🗑️ Clear Chat"):
            st.session_state.chat_history = []
            st.session_state.calorie_targets = []  # Clear calorie targets too
            st.rerun()


def _process_chat_input(user_input: str, client, user_profile: dict, session_state) -> str:
    """Process user chat input and generate meal plan response."""
    import re

    # Extract parameters from user input
    params = _extract_parameters(user_input, user_profile, session_state)

    # Check if user specified multiple calorie targets (for multiple people)
    custom_calories = params.get("custom_calories", [])

    # Update session state with the accumulated calorie targets
    if custom_calories:
        session_state.calorie_targets = custom_calories

    if custom_calories:
        # User wants recipes for multiple people with different calorie targets
        # Since API doesn't support custom calorie overrides, we'll use LLM directly
        # to generate recipes for each specific calorie target
        import sys
        import os
        import pandas as pd

        # Add parent directory to path for imports
        current_dir = os.path.dirname(os.path.abspath(__file__))
        parent_dir = os.path.dirname(os.path.dirname(current_dir))
        if parent_dir not in sys.path:
            sys.path.insert(0, parent_dir)

        from meal_planner.llm_planner import llm_suggest_recipes
        from meal_planner.planners import MealRequest
        from meal_planner.data_utils import get_data, PlannerData, load_recipes, load_synonyms
        import streamlit as st

        responses = []
        meal_types = params.get("meals", ["breakfast", "lunch", "dinner"])

        # Inform user if we're using accumulated targets from previous messages
        is_follow_up = len(custom_calories) > 1 and session_state and hasattr(session_state, 'calorie_targets') and len(session_state.calorie_targets) > 0

        # Get default planner data
        data = get_data(user_id=None, db=None)

        # Get user's actual pantry from API and override
        pantry_result = client.get_pantry()
        user_pantry_items = []

        if pantry_result.get("success"):
            pantry_data = pantry_result.get("data", [])
            if isinstance(pantry_data, list):
                user_pantry_items = pantry_data

        # Build pantry dataframe from user's items and override data.pantry
        if user_pantry_items:
            # Create pantry dataframe with correct column names
            pantry_records = []
            for item in user_pantry_items:
                ingredient_name = item.get("ingredient_name", item.get("ingredient", ""))
                if ingredient_name:
                    pantry_records.append({
                        "ingredient": ingredient_name,
                        "quantity": item.get("quantity", 0),
                        "unit": item.get("unit", "g")
                    })

            if pantry_records:
                # Build the pantry dataframe
                user_pantry_df = pd.DataFrame(pantry_records)

                # Apply canonicalization to match system expectations
                from meal_planner.data_utils import canonicalize_name, build_synonym_dict, convert_quantity, build_unit_dict
                syn_map = build_synonym_dict(data.synonyms)
                unit_map = build_unit_dict(data.unit_conversions)

                user_pantry_df["ingredient"] = user_pantry_df["ingredient"].apply(
                    lambda x: canonicalize_name(x, syn_map)
                )

                # Convert units to grams
                converted_qty = []
                converted_unit = []
                for _, row in user_pantry_df.iterrows():
                    q, u = convert_quantity(row["quantity"], row["unit"], "g", unit_map)
                    converted_qty.append(q)
                    converted_unit.append(u)
                user_pantry_df["qty"] = converted_qty
                user_pantry_df["unit"] = converted_unit

                # Override the default pantry with user's pantry
                data.pantry = user_pantry_df

        for idx, cal_target in enumerate(custom_calories, 1):
            try:
                # Create meal request with the specific calorie target
                # Only create ONE request per person (not per meal type)
                # Use the first meal type from the list (e.g., "breakfast")
                primary_meal = meal_types[0] if meal_types else "breakfast"

                meal_requests = [
                    MealRequest(
                        user_id=f"user_{idx}_custom",
                        meal=primary_meal,
                        target_calories=cal_target
                    )
                ]

                # Call LLM planner with custom targets
                st.write(f"🔍 Requesting {len(meal_requests)} meal(s) for Person {idx} ({cal_target} kcal)")
                st.write(f"🔍 Pantry has {len(data.pantry)} items")

                plan_result = llm_suggest_recipes(data, meal_requests)

                # Show raw LLM response for debugging
                if hasattr(plan_result, 'raw_response') and plan_result.raw_response:
                    st.write(f"🔍 Response preview: {plan_result.raw_response[:150]}...")
                    with st.expander(f"🔍 FULL GEMINI RESPONSE for Person {idx}"):
                        st.code(plan_result.raw_response, language="text")
                else:
                    st.warning("⚠️ No raw response available (restart Streamlit to enable)")

                st.write(f"🔍 Parsed {len(plan_result.assignments)} recipe(s)")

                if plan_result.assignments:
                    for a in plan_result.assignments:
                        st.write(f"   - {a.get('recipe_name')} ({a.get('calories')} cal, {len(a.get('instructions', ''))} chars instructions)")

                # Extract and format recipes for this person
                response = f"### 👤 Person {idx} ({cal_target} kcal target)\n\n"
                assignments = plan_result.assignments

                if assignments:
                    # Group by meal type
                    for meal_type in meal_types:
                        meal_assignments = [a for a in assignments if a.get("meal") == meal_type]
                        if meal_assignments:
                            for assignment in meal_assignments:
                                recipe = assignment.get("recipe_name", "Unknown Recipe")
                                portion = assignment.get("portion", 1.0)
                                calories = assignment.get("calories", 0)
                                instructions = assignment.get("instructions", "")

                                if portion is None:
                                    portion = 1.0
                                if calories is None:
                                    calories = 0

                                if recipe and recipe != "Unknown Recipe":
                                    response += f"**{recipe}** ({portion:.0%} portion) - {calories:.0f} kcal\n\n"

                                    # Add cooking instructions if available
                                    if instructions:
                                        response += f"{instructions}\n\n"

                    # If no valid recipes, show message
                    if response.endswith(f"### 👤 Person {idx} ({cal_target} kcal target)\n\n"):
                        response += "❌ No recipes could be generated for this calorie target.\n\n"
                else:
                    response += "❌ No recipes could be generated for this calorie target.\n\n"

                responses.append(response)

            except Exception as e:
                responses.append(f"### 👤 Person {idx} ({cal_target} kcal target)\n\n❌ Error generating recipes: {str(e)}\n\n")

        if responses:
            # Save meal plan to database via API
            # Note: This is a simplified save - we're saving one plan representing all people
            try:
                # We'll save this as an "llm_only" plan with the total assignments
                save_result = client.create_meal_plan(
                    mode="llm_only",
                    days=params.get("days", 1),
                    meals=meal_types,
                    strict_pantry=params.get("strict_pantry", False),
                    delta_calories=100
                )
                # Silently succeed - don't notify user about database save
            except Exception as save_error:
                # Log but don't show error to user
                import streamlit as st
                st.write(f"🔍 Debug: Plan save skipped ({str(save_error)})")

            header = "🍽️ Your Meal Plan\n\n"

            # Add context info if using accumulated targets
            if is_follow_up:
                header += f"*Planning for {len(custom_calories)} people with targets: {', '.join(str(c) for c in custom_calories)} kcal*\n\n"

            header += "---\n\n"
            return header + "\n---\n\n".join(responses) + "\n\n✨ Need different options? Just ask for more!"
        else:
            return "Couldn't generate meal plans for the specified calorie targets."
    else:
        # Single person plan (original behavior)
        plan_result = client.create_meal_plan(
            mode=params.get("mode", "hybrid"),
            days=params.get("days", 1),
            meals=params.get("meals", ["breakfast", "lunch", "dinner"]),
            strict_pantry=params.get("strict_pantry", False),
            delta_calories=params.get("delta_calories", 100),
        )

        if not plan_result["success"]:
            error = plan_result.get("error", {})
            return f"Couldn't generate a meal plan: {error.get('detail', 'Unknown error')}"

        # Format the response
        plan_data = plan_result.get("data", {})
        return _format_meal_plan(plan_data)


def _extract_parameters(user_input: str, user_profile: dict, session_state=None) -> dict:
    """Extract meal planning parameters from user input."""
    import re

    params = {
        "mode": "hybrid",
        "days": 1,
        "meals": ["breakfast", "lunch", "dinner"],
        "strict_pantry": False,
        "delta_calories": 100,
        "custom_calories": [],  # For multiple people with different targets
        "num_people": 1,  # Number of people requesting meals
    }

    # Check if this is a follow-up request to add more people
    follow_up_patterns = [
        r'one more\s+(?:guest|person|people)',
        r'another\s+(?:guest|person|people)',
        r'add(?:ing)?\s+(?:one|a|another)',
        r'(?:one|a)\s+more',
        r'extra\s+(?:guest|person|people)',
    ]
    is_follow_up = any(re.search(pattern, user_input.lower()) for pattern in follow_up_patterns)

    # Get previous calorie targets from session state
    previous_targets = []
    if session_state and hasattr(session_state, 'calorie_targets'):
        previous_targets = list(session_state.calorie_targets)

    # Check if this is a fresh request (not a follow-up)
    fresh_request_patterns = [
        r'(?:i want|i need|plan|create|make|suggest|give me)',
        r'new meal plan',
        r'different meal',
        r'start over',
    ]
    is_fresh_request = any(re.search(pattern, user_input.lower()) for pattern in fresh_request_patterns)

    # If it's a fresh request and NOT a follow-up, clear previous targets
    if is_fresh_request and not is_follow_up:
        previous_targets = []

    # Check for "X people" pattern to detect multiple people requests
    people_match = re.search(r'(\d+)\s+people', user_input.lower())
    num_people = 1
    if people_match:
        num_people = int(people_match.group(1))
        params["num_people"] = num_people

    # Look for "Y calories each" pattern for same calorie target for all people
    each_pattern = re.search(r'(\d{2,4})\s*(?:cal|kcal|calories)\s+each', user_input.lower())
    if each_pattern and num_people > 1:
        # User wants same calorie amount for each person
        cal_target = int(each_pattern.group(1))
        params["custom_calories"] = [cal_target] * num_people
        params["mode"] = "llm_only"

        # Check if pantry is mentioned with "each" pattern
        if any(re.search(phrase, user_input.lower()) for phrase in ["use.*pantry", "from.*pantry", "using.*pantry", "with.*pantry"]):
            params["strict_pantry"] = True

    # Look for multiple calorie targets (e.g., "400, 200, 700 calories")
    # Patterns: "100, 200", "400 cal, 200 cal", "one for 100 cal, another for 200 cal", etc.
    # Only if we haven't already found "X calories each" pattern
    if not params["custom_calories"]:
        # Find all calorie numbers in the input
        # Pattern matches: "100 cal", "200 calories", "300 kcal", etc.
        calorie_matches = re.findall(r'(\d{2,4})\s*(?:cal|kcal|calories)', user_input.lower())

        # Convert to integers and deduplicate while preserving order
        custom_calories = []
        seen = set()
        for cal_str in calorie_matches:
            cal_val = int(cal_str)
            if cal_val not in seen:
                custom_calories.append(cal_val)
                seen.add(cal_val)

        # If this is a follow-up request, accumulate with previous targets
        if is_follow_up and previous_targets:
            # Add previous targets first, then new ones
            # Don't deduplicate here - different people can have same calorie targets
            accumulated_targets = list(previous_targets) + custom_calories
            custom_calories = accumulated_targets

        # Use custom calories if:
        # 1. We found multiple unique calorie targets in this message, OR
        # 2. This is a follow-up request (even with single target)
        if len(custom_calories) >= 2 or (is_follow_up and len(custom_calories) >= 1):
            params["custom_calories"] = custom_calories[:10]  # Max 10 people
            params["mode"] = "llm_only"

    # Look for number of days
    day_match = re.search(r'(\d+)\s*(?:day|week)', user_input.lower())
    if day_match:
        days = int(day_match.group(1))
        if "week" in user_input.lower():
            days = days * 7
        params["days"] = min(days, 14)  # Cap at 14 days

    # Look for specific meals
    meals = []
    if any(word in user_input.lower() for word in ["breakfast", "morning"]):
        meals.append("breakfast")
    if any(word in user_input.lower() for word in ["lunch", "midday"]):
        meals.append("lunch")
    if any(word in user_input.lower() for word in ["dinner", "supper", "evening"]):
        meals.append("dinner")

    if meals:
        params["meals"] = meals
    else:
        params["meals"] = ["breakfast", "lunch", "dinner"]

    # Check if user explicitly references their SAVED pantry
    strict_phrases = ["use.*pantry", "from.*pantry", "using.*pantry", "with.*pantry"]
    pantry_mode_requested = any(re.search(phrase, user_input.lower()) for phrase in strict_phrases)

    # Check if user is asking "what can I make with X" (specific ingredients)
    ingredient_query = "what can i make" in user_input.lower() or "what can i" in user_input.lower() and "make" in user_input.lower()

    # Look for AI/planning mode preference (unless already set by custom calories)
    if not params["custom_calories"]:  # Don't override if custom calories detected
        if "ai" in user_input.lower() or "smart" in user_input.lower():
            params["mode"] = "llm_only"
        elif "fast" in user_input.lower():
            params["mode"] = "greedy"
        elif pantry_mode_requested:
            # When user explicitly asks to use pantry, use LLM mode which can suggest
            # recipes with any combination of pantry ingredients
            params["mode"] = "llm_only"
            params["strict_pantry"] = True
        elif ingredient_query:
            # When user asks about making meals with specific ingredients, use LLM
            params["mode"] = "llm_only"
            params["strict_pantry"] = False
        else:
            # Default to hybrid mode for general requests
            params["mode"] = "hybrid"
            params["strict_pantry"] = False

    # If pantry mode requested and custom calories, enable strict pantry
    if pantry_mode_requested and params["custom_calories"]:
        params["strict_pantry"] = True

    return params


def _format_meal_plan(plan_data: dict) -> str:
    """Format meal plan data into a readable response."""
    if not plan_data:
        return "Sorry, I couldn't generate a meal plan. Please try adjusting your preferences."

    # Ensure plan_data is a dict
    if not isinstance(plan_data, dict):
        return "Sorry, I couldn't generate a meal plan. Invalid response format."

    response = "### 🍽️ Your Meal Plan\n\n"

    assignments = plan_data.get("plan", [])
    if not assignments:
        return response + "No meals could be generated with the current parameters."

    # Ensure assignments is a list
    if not isinstance(assignments, list):
        return "Sorry, I couldn't generate a meal plan. Invalid response format."

    # Group assignments by meal type
    meals_dict = {}
    for assignment in assignments:
        meal = assignment.get("meal", "").capitalize()
        if meal not in meals_dict:
            meals_dict[meal] = []
        meals_dict[meal].append(assignment)

    # Format each meal
    for meal_type in ["Breakfast", "Lunch", "Dinner"]:
        if meal_type in meals_dict:
            response += f"#### {meal_type}\n"
            for assignment in meals_dict[meal_type]:
                recipe = assignment.get("recipe_name", "Unknown Recipe")
                portion = assignment.get("portion", 1.0)
                calories = assignment.get("calories", 0)

                # Handle None values
                if portion is None:
                    portion = 1.0
                if calories is None:
                    calories = 0

                response += f"- **{recipe}** ({portion:.0%} portion) - {calories:.0f} kcal\n"
            response += "\n"

    # Add metrics
    response += "---\n\n### 📊 Plan Quality\n"
    metrics = plan_data.get("metrics", {})
    if metrics:
        calorie_mae = metrics.get('calorie_mae', 'N/A')
        if calorie_mae and calorie_mae != 'N/A':
            try:
                calorie_mae = f"{float(calorie_mae):.1f}"
            except (TypeError, ValueError):
                calorie_mae = 'N/A'
        response += f"- **Calorie Accuracy:** {calorie_mae} kcal MAE\n"

        pantry_util = metrics.get('pantry_utilization', {})
        if pantry_util and isinstance(pantry_util, dict):
            util_frac = pantry_util.get('utilization_fraction')
            if util_frac is not None:
                try:
                    util_frac_str = f"{float(util_frac):.1%}"
                    response += f"- **Pantry Utilization:** {util_frac_str}\n"
                except (TypeError, ValueError):
                    pass

    response += "\n✨ Need more variety? Just ask for another plan!\n"

    return response


if __name__ == "__main__":
    show_chat()
