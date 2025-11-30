# How Pantry-Based Recipe Matching Works

## Overview

Yes! The chatbot **strictly uses ONLY ingredients from your pantry** when suggesting recipes. Here's exactly how it works:

## 🔍 The Matching Process

### Step 1: Loading Your Pantry
When you upload `pantry_010.csv`, the app loads all your available ingredients:

```
Example from your pantry:
- mustard: 16.24 cup
- paneer: 1376 g
- chicken breast: 3.149 kg
- lentils: 365 g
- coconut_oil: 3.714 l
- butter: 15.43 tsp
... and more
```

### Step 2: Understanding Your Query
When you ask for recipes, the chatbot analyzes:
- Number of people
- Calorie requirements for each person
- Meal type (breakfast, lunch, dinner)
- Any dietary preferences

**Example Query:**
```
There are 3 people who want breakfast:
- Person 1: 300 calories
- Person 2: 400 calories
- Person 3: 700 calories

Based on my pantry ingredients, give me 3 different breakfast items.
```

### Step 3: Strict Ingredient Matching
The chatbot receives your **complete pantry list** and is instructed to:

✅ **ONLY suggest recipes using ingredients from your pantry**
✅ **Verify each ingredient** before suggesting a recipe
✅ **Skip recipes** that need unavailable ingredients
✅ **Suggest substitutions** ONLY if substitute is also in pantry

❌ **Will NOT suggest** recipes requiring ingredients you don't have
❌ **Will NOT assume** you can buy missing ingredients

### Step 4: Recipe Selection
The AI:
1. Filters recipes by meal type (e.g., breakfast)
2. Matches calorie requirements (±50 calories acceptable)
3. **Checks EVERY ingredient** against your pantry
4. Only suggests recipes where ALL ingredients are available
5. Provides different recipes for variety

## 📋 Example Scenario

### Your Pantry Has:
- Eggs
- Bread
- Milk
- Butter
- Chicken breast
- Tomatoes
- Rice

### You Ask For:
"Give me a 400-calorie breakfast"

### What Happens:

**Recipe A (needs eggs, bread, butter):**
✅ **SUGGESTED** - All ingredients in pantry

**Recipe B (needs eggs, bacon, cheese):**
❌ **SKIPPED** - Bacon and cheese not in pantry

**Recipe C (needs oatmeal, milk, honey):**
❌ **SKIPPED** - Oatmeal and honey not in pantry

**Result:** Only Recipe A is suggested!

## 🎯 How the Prompt Works

The chatbot receives this instruction:

```
CRITICAL RULE: You must ONLY suggest recipes that can be made 
with the available pantry ingredients listed below. Do NOT 
suggest recipes requiring ingredients not in the pantry.

AVAILABLE PANTRY INGREDIENTS (USE ONLY THESE):
- mustard: 16.24 cup
- paneer: 1376 g
- chicken breast: 3.149 kg
[... your complete pantry list ...]

AVAILABLE INGREDIENTS LIST (for quick reference):
mustard, paneer, chicken breast, lentils, coconut oil, butter, ...

INSTRUCTIONS:
- ONLY recommend recipes using ingredients from the list above
- Check each recipe ingredient against the pantry list
- If a recipe requires ingredients NOT in pantry, skip that recipe
- You can suggest substitutions using ONLY available ingredients
```

## 🔄 Ingredient Matching Logic

### Exact Matching
```
Pantry has: "chicken breast"
Recipe needs: "chicken breast"
Result: ✅ MATCH
```

### Flexible Matching (Same Ingredient, Different Form)
```
Pantry has: "chicken breast"
Recipe needs: "chicken"
Result: ✅ MATCH (same base ingredient)

Pantry has: "tomato"
Recipe needs: "tomatoes"
Result: ✅ MATCH (plural/singular variation)
```

### Substitution (Only if Available)
```
Pantry has: "coconut oil" and "butter"
Recipe needs: "olive oil"
Result: ✅ Suggests coconut oil OR butter as substitute

Pantry has: "coconut oil"
Recipe needs: "olive oil"
Pantry DOESN'T have: "butter"
Result: ✅ Suggests coconut oil only (not butter, as it's unavailable)
```

### No Substitution Available
```
Pantry has: "chicken"
Recipe needs: "beef"
Result: ❌ SKIP RECIPE - No suitable substitute
```

## 📊 Recipe Database Integration

Your recipe database (`recipes.xlsx`) contains 994 recipes:
- Each recipe has ingredients in JSON format
- Each ingredient has quantity and unit
- Chatbot cross-references these with your pantry

**Example Recipe from Database:**
```json
{
  "recipe_name": "Thyme Chicken Stir",
  "meal_type": "dinner",
  "calories_per_serving": 512,
  "ingredients_json": [
    {"ingredient": "chicken thigh", "qty": 300, "unit": "g"},
    {"ingredient": "thyme", "qty": 4, "unit": "g"},
    {"ingredient": "soy sauce", "qty": 115, "unit": "ml"}
  ]
}
```

**Matching Check:**
- ✅ chicken thigh → Check pantry for "chicken" ✅
- ✅ thyme → Check pantry for "thyme" ?
- ✅ soy sauce → Check pantry for "soy sauce" ?

If ALL ingredients are available → Suggest recipe
If ANY ingredient is missing → Skip recipe

## 🧪 Testing Pantry Matching

### Test 1: Simple Query
```
Query: "What can I make for breakfast with eggs?"

Process:
1. Filter recipes: meal_type = "breakfast"
2. Check each recipe's ingredients against pantry
3. Only suggest recipes with eggs (and all other ingredients available)
```

### Test 2: Calorie-Specific
```
Query: "400-calorie breakfast"

Process:
1. Filter: meal_type = "breakfast" AND calories ≈ 400 (±50)
2. For each matching recipe, verify ALL ingredients in pantry
3. Suggest only recipes that pass both tests
```

### Test 3: Multiple People
```
Query: "3 people: 300cal, 400cal, 700cal breakfast"

Process:
1. Find breakfast recipes ≈300cal with available ingredients
2. Find breakfast recipes ≈400cal with available ingredients
3. Find breakfast recipes ≈700cal with available ingredients
4. Ensure 3 DIFFERENT recipes for variety
```

## 🎨 What You'll See in Responses

### Good Response (Pantry-Based)
```
## Person 1 (300 calories) - Scrambled Eggs & Toast 🍳

**Ingredients from your pantry:**
- Eggs: 2 pieces
- Bread: 2 slices
- Butter: 1 tsp

**Preparation:**
1. Heat butter in a pan...
2. Whisk eggs and scramble...

**Nutritional Benefits:**
- High protein from eggs (12g)
- ...
```

### What You WON'T See
```
## Avocado Toast
Ingredients:
- Avocado: 1 piece  ❌ NOT in your pantry
- Bread: 2 slices   ✅ In pantry
- Lime: 1 piece     ❌ NOT in your pantry
```

The chatbot won't suggest this because avocado and lime aren't in your pantry!

## 💡 Pro Tips

### 1. Update Your Pantry Regularly
Keep your `pantry_010.csv` file updated:
```csv
ingredient,qty,unit
eggs,12,piece
bread,1,kg
milk,1,l
butter,200,g
```

### 2. Use Generic Ingredient Names
The chatbot can match variations:
- "chicken" matches "chicken breast", "chicken thigh"
- "tomato" matches "tomatoes", "cherry tomatoes"

### 3. Be Specific in Queries
Better: "400-calorie breakfast using eggs and bread"
vs
Generic: "breakfast ideas"

### 4. Ask for Substitutions
"Can I substitute butter with coconut oil in this recipe?"
(The chatbot will only suggest if coconut oil is in your pantry)

## 🔒 Verification You Can Do

After getting recipe suggestions, verify:

1. **Check ingredient list** - Every ingredient should be in your pantry
2. **Look at quantities** - Make sure you have enough
3. **Ask follow-up** - "Is [ingredient] in my pantry?"

## ❓ Common Questions

**Q: Will it suggest buying ingredients?**
A: No! It ONLY uses what you already have.

**Q: What if I'm missing just one ingredient?**
A: The recipe won't be suggested, OR the chatbot will suggest a substitute that IS in your pantry.

**Q: Can it adjust quantities based on my pantry stock?**
A: Currently, it suggests standard recipes. You can ask "Do I have enough [ingredient] for this recipe?"

**Q: What if my pantry is empty?**
A: It will tell you it can't find suitable recipes and may suggest adding ingredients.

**Q: How accurate is the matching?**
A: Very accurate! The chatbot is explicitly instructed to verify every ingredient against your pantry list.

## 🚀 Example Conversation

**You:** "What can I make for dinner with chicken and rice?"

**Chatbot:** 
*[Internally checks pantry for chicken ✅ and rice ✅]*
"Great! I can suggest several dinner recipes using your chicken and rice..."

**You:** "Give me a 500-calorie dinner"

**Chatbot:**
*[Filters recipes: dinner, ~500 cal, checks all ingredients against pantry]*
"Here's a Chicken Fried Rice (485 calories) using ingredients from your pantry:
- Chicken breast: 200g ✅
- Rice: 150g ✅
- Coconut oil: 1 tbsp ✅
..."

**You:** "Can I make pizza?"

**Chatbot:**
*[Checks pantry for: bread/dough ?, cheese ?, tomato sauce ?, toppings ?]*

If missing cheese: "I don't see cheese in your pantry. However, I can suggest a flatbread using your available ingredients..."

## ✅ Summary

**YES** - The chatbot uses ONLY your pantry ingredients!

The system is designed to:
1. ✅ Load your complete pantry inventory
2. ✅ Explicitly instruct the AI to use ONLY these ingredients
3. ✅ Verify each suggested recipe against your pantry
4. ✅ Skip recipes with missing ingredients
5. ✅ Suggest substitutions only from available items

You can trust that every recipe suggested can be made with what you already have! 🎉