"""
LLM-based meal planner using Gemini API.

This module implements an actual LLM-powered meal planning approach that:
- Takes user's available pantry ingredients
- Uses Gemini to suggest recipes that can be made with those ingredients
- Suggests portion sizes and calorie estimates
- Creates meal assignments based on LLM suggestions
"""

from __future__ import annotations

import json
import re
from typing import Dict, List, Optional
from loguru import logger
import pandas as pd

import google.generativeai as genai
from .data_utils import PlannerData
from .planners import MealRequest, PlanResult
from config.settings import get_api_key


def _format_pantry_for_llm(data: PlannerData) -> str:
    """Format pantry contents as a readable string for LLM context."""
    if data.pantry.empty:
        return "User has an empty pantry."

    pantry_items = []
    for _, row in data.pantry.iterrows():
        ingredient = row.get("ingredient", "")
        # Check both 'qty' (from data_utils conversion) and 'quantity' (raw)
        qty = row.get("qty") or row.get("quantity", 0)
        unit = row.get("unit", "g")

        if qty and qty > 0:
            pantry_items.append(f"- {ingredient.capitalize()}: {qty:.1f} {unit}")

    if not pantry_items:
        return "User has an empty or very minimal pantry."

    return "User's available pantry items:\n" + "\n".join(pantry_items)


def _format_meal_requests_for_llm(meal_requests: List[MealRequest]) -> str:
    """Format meal requests as a readable string for LLM context."""
    if not meal_requests:
        return "No meal requests specified."

    requests_text = []
    for req in meal_requests:
        requests_text.append(
            f"- {req.meal.capitalize()} for {req.user_id}: "
            f"target ~{req.target_calories:.0f} calories"
        )

    return "Meal requests:\n" + "\n".join(requests_text)


def _generate_dynamic_examples(pantry_df: pd.DataFrame, meal_requests: List[MealRequest]) -> str:
    """
    Generate example recipes based on actual pantry ingredients and meal requests.
    Shows Gemini what kinds of recipes to create with available items.
    """
    if pantry_df.empty or not meal_requests:
        return "- [Recipe made from available pantry items] - [appropriate calorie count]"

    # Get ingredient names from pantry
    ingredients = pantry_df["ingredient"].tolist() if "ingredient" in pantry_df.columns else []

    if not ingredients:
        return "- [Recipe made from available pantry items] - [appropriate calorie count]"

    # Limit to 3-4 example recipes with varied calorie targets
    examples = []

    # Generate examples based on available ingredients and meal requests
    # Create a simple combination of ingredients for each example
    for idx, req in enumerate(meal_requests[:3]):  # Max 3 examples
        if idx >= len(ingredients):
            break

        # Build a recipe name from 2-3 pantry ingredients
        ing_subset = ingredients[idx:min(idx + 2, len(ingredients))]
        recipe_name = " and ".join([ing.capitalize() for ing in ing_subset])

        # Add meal type to make it specific
        recipe_name = f"{recipe_name} {req.meal.capitalize()}"

        # Use the target calorie from meal request
        calorie_target = int(req.target_calories)

        examples.append(f"- {recipe_name} - {calorie_target} calories")

    # If we couldn't generate examples, provide a generic one
    if not examples:
        examples.append(f"- Recipe from {ingredients[0].capitalize()} and other pantry items - {meal_requests[0].target_calories:.0f} calories")

    return "\n".join(examples)


def _parse_llm_response(response_text: str) -> List[Dict]:
    """
    Parse LLM response into meal assignments.
    Expects JSON format with recipe details.
    """
    assignments = []

    # Extract JSON from response (handle markdown code blocks or plain JSON)
    json_match = re.search(r'```json\s*(.*?)\s*```', response_text, re.DOTALL | re.IGNORECASE)
    if json_match:
        json_text = json_match.group(1)
        logger.info("Found JSON in markdown code block")
    else:
        # Try to find JSON array directly
        json_match = re.search(r'\[\s*\{.*?\}\s*\]', response_text, re.DOTALL)
        if json_match:
            json_text = json_match.group(0)
            logger.info("Found JSON array directly in response")
        else:
            logger.error("❌ NO JSON FOUND IN RESPONSE!")
            logger.error(f"Response was: {response_text}")

            # Try to extract ANYTHING that looks like JSON (more lenient)
            # Look for [ ... ] with any content
            lenient_match = re.search(r'\[.*\]', response_text, re.DOTALL)
            if lenient_match:
                logger.warning("Trying lenient JSON extraction...")
                json_text = lenient_match.group(0)
            else:
                return []

    # Parse JSON
    try:
        recipes = json.loads(json_text)
        logger.info(f"Parsed JSON successfully: {json.dumps(recipes, indent=2)}")

        if not isinstance(recipes, list):
            logger.warning(f"Parsed JSON is not a list: {type(recipes)}")
            return []

        for recipe in recipes:
            if not isinstance(recipe, dict):
                logger.warning(f"Recipe item is not a dict: {type(recipe)}")
                continue

            dish_name = recipe.get("dish", "Unknown Recipe")
            calories = recipe.get("calories", 0)
            ingredients = recipe.get("ingredients", [])
            steps = recipe.get("steps", [])

            # Build instructions text
            instructions = ""

            if ingredients:
                instructions += "**Ingredients:**\n"
                for ing in ingredients:
                    if isinstance(ing, dict):
                        item = ing.get("item", "")
                        amount = ing.get("amount", "")
                        instructions += f"- {item}: {amount}\n"
                    else:
                        instructions += f"- {ing}\n"
                instructions += "\n"

            if steps:
                instructions += "**Steps:**\n"
                for i, step in enumerate(steps, 1):
                    instructions += f"{i}. {step}\n"

            # Valid recipe found
            logger.info(f"Valid recipe parsed: '{dish_name}' - {calories} cal")
            assignments.append({
                "recipe_name": dish_name,
                "calories": float(calories),
                "portion": 1.0,
                "status": "ok",
                "instructions": instructions.strip()
            })

    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse JSON: {e}")
        logger.debug(f"JSON text: {json_text[:500]}")
        return []
    except Exception as e:
        logger.error(f"Failed to process recipes: {e}")
        return []

    return assignments


def _get_recipe_instructions(recipe_name: str, pantry_df: pd.DataFrame, target_calories: float) -> str:
    """
    Fetch detailed cooking instructions for a recipe from Gemini.

    Args:
        recipe_name: Name of the recipe
        pantry_df: Available pantry ingredients
        target_calories: Target calorie amount

    Returns:
        Detailed recipe with ingredients and cooking instructions
    """
    try:
        api_key = get_api_key()
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-2.0-flash")

        # Get ingredient list from pantry
        ingredients = pantry_df["ingredient"].tolist() if "ingredient" in pantry_df.columns else []
        available_ingredients = ", ".join([ing.capitalize() for ing in ingredients])

        # ULTRA-STRICT prompt for cooking instructions
        instruction_prompt = f"""OUTPUT ONLY COOKING INSTRUCTIONS. NO PREAMBLE. NO EXPLANATIONS.

Recipe: {recipe_name}
Available: {available_ingredients}
Target: {target_calories:.0f} cal

OUTPUT FORMAT (EXACTLY):
Ingredients:
- [Ingredient]: [quantity]
- [Ingredient]: [quantity]

Instructions:
1. [step]
2. [step]
3. [step]

Prep Time: [X] min
Cooking Time: [X] min
Total Time: [X] min

RESPOND WITH ONLY THE FORMAT ABOVE. NO EXTRA TEXT."""

        response = model.generate_content(instruction_prompt)

        if not response or not response.text:
            return ""

        # Only return lines that are actual recipe content (not explanations)
        lines = response.text.strip().split('\n')
        recipe_lines = []

        for line in lines:
            line = line.strip()
            # Include lines that look like recipe content
            if (line and
                not line.lower().startswith('okay') and
                not line.lower().startswith('here') and
                not line.lower().startswith('based') and
                not line.lower().startswith('sure') and
                not line.lower().startswith('note') and
                len(line) > 0):
                recipe_lines.append(line)

        return '\n'.join(recipe_lines) if recipe_lines else ""

    except Exception as e:
        logger.error(f"Failed to get recipe instructions: {e}")
        return ""


def llm_suggest_recipes(
    data: PlannerData,
    meal_requests: List[MealRequest],
) -> PlanResult:
    """
    Use Gemini API to suggest recipes based on available pantry ingredients.

    Args:
        data: PlannerData with pantry and profile information
        meal_requests: List of meal requests with calorie targets

    Returns:
        PlanResult with LLM-suggested meal assignments
    """
    try:
        logger.info(f"Starting LLM-based planner with {len(meal_requests)} meal requests")

        # Initialize Gemini API
        api_key = get_api_key()
        genai.configure(api_key=api_key)
        # Use the latest available Gemini model (gemini-2.0-flash)
        model = genai.GenerativeModel("gemini-2.0-flash")

        # Format context
        pantry_info = _format_pantry_for_llm(data)
        requests_info = _format_meal_requests_for_llm(meal_requests)

        # Generate dynamic examples based on actual pantry ingredients
        examples = _generate_dynamic_examples(data.pantry, meal_requests)

        # Create prompt that generates FULL recipe details in JSON format
        # JSON is more reliable than custom formats with LLMs
        prompt = f"""Generate breakfast recipes as a JSON array.

{pantry_info}

{requests_info}

OUTPUT: Return ONLY a valid JSON array with this structure (no other text):

[
  {{
    "dish": "recipe name (5-40 chars)",
    "calories": calorie_number,
    "ingredients": [
      {{"item": "ingredient name", "amount": "quantity with unit"}}
    ],
    "steps": [
      "brief step 1",
      "brief step 2"
    ]
  }}
]

RULES:
- Generate EXACTLY {len(meal_requests)} recipe object(s)
- Use ONLY pantry ingredients listed above
- Match calorie targets within ±10%
- Keep steps brief (2-4 steps)
- Return ONLY the JSON array, no explanations

JSON OUTPUT:
"""

        # Try up to 3 times to get a valid response
        max_retries = 3
        suggested_recipes = []

        for attempt in range(max_retries):
            logger.info(f"Calling Gemini API (attempt {attempt + 1}/{max_retries})...")

            try:
                response = model.generate_content(prompt)

                if not response.text:
                    logger.warning(f"Attempt {attempt + 1}: Gemini API returned empty response")
                    continue

                logger.info(f"Attempt {attempt + 1} FULL RESPONSE:\n{response.text}\n---END RESPONSE---")

                # Store the raw response for debugging
                raw_response_text = response.text

                # Parse response into assignments
                suggested_recipes = _parse_llm_response(response.text)
                logger.info(f"Parser extracted {len(suggested_recipes)} recipes from response")

                if suggested_recipes:
                    logger.info(f"Successfully parsed {len(suggested_recipes)} recipes on attempt {attempt + 1}")
                    break
                else:
                    logger.warning(f"Attempt {attempt + 1}: Could not parse recipes from response")

            except Exception as api_error:
                logger.error(f"Attempt {attempt + 1} failed: {api_error}")
                continue

        if not suggested_recipes:
            logger.warning("All attempts failed to get valid recipes")
            return PlanResult(
                mode="llm_only",
                assignments=[],
                explanation="Could not parse recipe suggestions from LLM response.",
                raw_response=raw_response_text if 'raw_response_text' in locals() else None
            )

        # Build assignments list
        assignments = []
        request_idx = 0

        for recipe in suggested_recipes:
            if request_idx >= len(meal_requests):
                break

            req = meal_requests[request_idx]
            request_idx += 1

            recipe_name = recipe.get("recipe_name", "LLM Suggestion")
            calories = recipe.get("calories", req.target_calories)
            instructions = recipe.get("instructions", "")  # Already included in parsed response

            assignment = {
                "user_id": req.user_id,
                "meal": req.meal,
                "recipe_id": None,  # LLM-suggested recipes don't have IDs in database
                "recipe_name": recipe_name,
                "calories": calories,
                "portion": recipe.get("portion", 1.0),
                "status": "ok",
                "reason": f"LLM-suggested recipe using available ingredients.",
                "instructions": instructions,  # Cooking instructions from structured response
            }
            assignments.append(assignment)

        # Fill remaining requests with "no suggestion" if LLM didn't suggest enough
        while request_idx < len(meal_requests):
            req = meal_requests[request_idx]
            assignments.append({
                "user_id": req.user_id,
                "meal": req.meal,
                "recipe_id": None,
                "recipe_name": None,
                "calories": None,
                "status": "no_suggestion",
                "reason": "LLM did not suggest enough recipes.",
            })
            request_idx += 1

        logger.info(f"LLM planner created {len(assignments)} assignments")

        explanation = (
            "LLM-based planner: Used Gemini API to suggest recipes based on your "
            "available pantry ingredients. This approach is flexible and can suggest "
            "creative meals even when the exact recipes aren't in our database."
        )

        return PlanResult(
            mode="llm_only",
            assignments=assignments,
            explanation=explanation,
            raw_response=raw_response_text if 'raw_response_text' in locals() else None
        )

    except Exception as e:
        logger.error(f"LLM planner failed: {e}", exc_info=True)
        return PlanResult(
            mode="llm_only",
            assignments=[],
            explanation=f"LLM-based planning failed: {str(e)}"
        )
