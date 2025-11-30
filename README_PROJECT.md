
# Cooking Chatbot + Pantry Meal Planner (Aligned with Proposal)

This project now contains **two related components**:

1. `recipe_chatbot.py` (original)
   - A Streamlit-based recipe chatbot using Gemini.
   - Lets you upload pantry and recipe files and ask free-form questions.
   - You can keep using this as a lightweight LLM front-end.

2. `meal_planner/` (new)
   - A structured implementation of the **Pantry-Only Multi-User Meal Planner**
     described in your project proposal.
   - Provides:
     - Data normalization and canonicalization.
     - Greedy and MILP-based planners.
     - FastAPI backend with `/plan` and `/validate`.
     - Experiment runner and simple visualizations.
     - A user study protocol template.

## How to Use the Meal Planner Backend

```bash
# Install dependencies
pip install -r requirements.txt

# Run the API server (from this folder)
uvicorn meal_planner.api:app --reload
```

Then, in another terminal, you can run experiments and plots, or build a Streamlit
UI that calls `http://localhost:8000/plan` instead of talking directly to Gemini.

You can replace the small example datasets in `meal_planner/data/` with your real
data files, as long as you keep the column names consistent.
