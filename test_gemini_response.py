"""
Standalone test to debug Gemini responses.
Run this to see exactly what Gemini returns without Streamlit complexity.
"""

import google.generativeai as genai
from config.settings import get_api_key
import json

# Initialize Gemini
api_key = get_api_key()
genai.configure(api_key=api_key)
model = genai.GenerativeModel("gemini-2.0-flash")

# Test pantry data
pantry_info = """User's available pantry items:
- Mutton: 500.0 g
- Tomato: 300.0 g
- Onion: 200.0 g"""

# Test meal requests
requests_info = """Meal requests:
- Breakfast for user_1_custom: target ~100 calories
- Breakfast for user_2_custom: target ~200 calories"""

# Prompt (exact same as in llm_planner.py)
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
- Generate EXACTLY 2 recipe object(s)
- Use ONLY pantry ingredients listed above
- Match calorie targets within ±10%
- Keep steps brief (2-4 steps)
- Return ONLY the JSON array, no explanations

JSON OUTPUT:
"""

print("=" * 80)
print("SENDING PROMPT TO GEMINI:")
print("=" * 80)
print(prompt)
print("=" * 80)
print("\nCALLING GEMINI API...\n")
print("=" * 80)

# Call Gemini
response = model.generate_content(prompt)

print("RAW GEMINI RESPONSE:")
print("=" * 80)
print(response.text)
print("=" * 80)

# Try to parse as JSON
print("\nPARSING ATTEMPT:")
print("=" * 80)

import re

# Extract JSON from response
json_match = re.search(r'```json\s*(.*?)\s*```', response.text, re.DOTALL | re.IGNORECASE)
if json_match:
    json_text = json_match.group(1)
    print("Found JSON in markdown code block")
else:
    json_match = re.search(r'\[\s*\{.*?\}\s*\]', response.text, re.DOTALL)
    if json_match:
        json_text = json_match.group(0)
        print("Found JSON array directly")
    else:
        print("❌ NO JSON FOUND IN RESPONSE!")
        json_text = None

if json_text:
    print("\nEXTRACTED JSON:")
    print("-" * 80)
    print(json_text)
    print("-" * 80)

    try:
        recipes = json.loads(json_text)
        print("\n✅ JSON PARSED SUCCESSFULLY!")
        print("\nPARSED STRUCTURE:")
        print(json.dumps(recipes, indent=2))

        print("\n" + "=" * 80)
        print("RECIPE VALIDATION:")
        print("=" * 80)

        for i, recipe in enumerate(recipes, 1):
            print(f"\nRecipe {i}:")
            dish = recipe.get("dish", "MISSING")
            cals = recipe.get("calories", "MISSING")
            ings = recipe.get("ingredients", [])
            steps = recipe.get("steps", [])

            print(f"  Dish: {dish}")
            print(f"  Calories: {cals}")
            print(f"  Ingredients count: {len(ings)}")
            print(f"  Steps count: {len(steps)}")

            # Check for garbage in dish name
            dish_lower = str(dish).lower()
            garbage_words = ['okay', 'given', 'based on', 'here are', 'limited']
            has_garbage = any(word in dish_lower for word in garbage_words)

            if has_garbage:
                print(f"  ⚠️  WARNING: Dish name contains garbage text!")
            else:
                print(f"  ✅ Dish name looks clean")

    except json.JSONDecodeError as e:
        print(f"\n❌ JSON PARSE ERROR: {e}")
else:
    print("\n❌ Could not extract JSON from response")

print("\n" + "=" * 80)
print("TEST COMPLETE")
print("=" * 80)
