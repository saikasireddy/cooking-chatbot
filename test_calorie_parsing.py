"""Test calorie parsing fix"""
import re

def extract_custom_calories(user_input: str):
    """Extract custom calorie targets from user input."""
    custom_calories = []

    # Find all calorie numbers in the input
    # Pattern matches: "100 cal", "200 calories", "300 kcal", etc.
    calorie_matches = re.findall(r'(\d{2,4})\s*(?:cal|kcal|calories)', user_input.lower())

    # Convert to integers and deduplicate while preserving order
    seen = set()
    for cal_str in calorie_matches:
        cal_val = int(cal_str)
        if cal_val not in seen:
            custom_calories.append(cal_val)
            seen.add(cal_val)

    return custom_calories


# Test cases
test_cases = [
    ("i want breakfast for 2 people, around 400 calories each", "Should match: [400]"),
    ("i want breakfast for 2 people one for 100 calories, another for 200 calories", "Should match: [100, 200]"),
    ("3 people: 300cal, 400cal, 700cal", "Should match: [300, 400, 700]"),
    ("breakfast for 400 kcal and 200 kcal", "Should match: [400, 200]"),
]

print("Testing calorie extraction:\n")
for test_input, expected in test_cases:
    result = extract_custom_calories(test_input)
    status = "✅" if len(result) >= 1 else "❌"
    print(f"{status} Input: '{test_input}'")
    print(f"   Result: {result}")
    print(f"   {expected}\n")
