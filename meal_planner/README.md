
# Pantry-Only Multi-User Meal Planner (Core Implementation)

This subfolder implements the main components promised in the project proposal:

1. **Data Layer & Normalization**
   - `data_utils.py`:
     - Loads recipes, pantry, profiles, synonyms, and unit conversions.
     - Canonicalizes ingredient names using synonyms (`synonyms_example.csv`).
     - Converts quantities to base units using unit conversions (`unit_conversions_example.csv`).
     - Builds a long `recipe × ingredient` table for optimization.

2. **Planners**
   - `planners.py`:
     - `build_meal_requests(...)` builds per-person, per-meal calorie targets.
     - `greedy_planner(...)` implements a pantry-aware greedy baseline.
     - `llm_only_planner(...)` is a stub for an LLM-only planner (currently reuses greedy).

   - `milp_model.py`:
     - Defines a MILP with portion variables `x_(user,meal,recipe)` in [0,1].
     - Enforces per-meal calorie constraints with +/- `delta_calories` tolerance.
     - Supports strict vs soft pantry modes via `MilpConfig`.
     - Solves using PuLP and returns a hybrid plan.

3. **Metrics & Evaluation**
   - `metrics.py`:
     - `compute_calorie_mae(...)`
     - `compute_pantry_utilization(...)`
     - `compute_portion_realism(...)`
     - `summarize_metrics(...)` for convenient /plan and /validate responses.

   - `experiments.py`:
     - `run_basic_experiments(...)` runs several configurations across modes
       (llm_only, greedy, hybrid) and saves `experiment_results.csv`.

   - `viz.py`:
     - Creates basic plots (Calorie MAE and pantry utilization) from `experiment_results.csv`.

4. **Chat / Intent Layer**
   - `chat_intent.py`:
     - `simple_intent_parser(chat_text, data)` parses a natural-language chat string into
       planning parameters (days, meals, strict/soft pantry, mode).
     - This is a deterministic stand-in for a real LLM-based intent parser.

5. **FastAPI Backend**
   - `api.py` exposes:
     - `POST /plan` → full plan + metrics + explanation.
     - `POST /validate` → metrics-only + explanation.
   - Uses Pydantic models:
     - `PlanRequest`
     - `PlanResponse`
     - `ValidateResponse`

6. **User Study Template**
   - `user_study_template.md` gives a concrete protocol for running the acceptability study
     promised in the proposal.

## Quickstart

From the project root (where `requirements.txt` lives), install dependencies and run:

```bash
pip install -r requirements.txt

# Run API
uvicorn meal_planner.api:app --reload

# In another terminal, run experiments
python -m meal_planner.experiments

# Visualize results
python -m meal_planner.viz
```

You can then:

- Call `POST /plan` and `POST /validate` from a client or from a Streamlit UI.
- Replace the example datasets in `data/` with your real `recipes.xlsx`, `pantry_*.csv`,
  `profiles_*.csv`, `synonyms.csv`, and `unit_conversions.csv` (keeping column names aligned).
