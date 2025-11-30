
"""
Planner utilities: build per-person, per-meal calorie targets and implement
a greedy baseline planner that does not use MILP.

This module covers:
- Candidate generation based on pantry and meal type.
- A simple greedy planner baseline (LLM-free).
- A stub "LLM-only" planner (where a real LLM could be integrated).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple, Literal, Optional

import pandas as pd

from .data_utils import PlannerData, get_data


MealName = str


@dataclass
class MealRequest:
    user_id: str
    meal: MealName
    target_calories: float


@dataclass
class PlanResult:
    mode: Literal["llm_only", "greedy", "hybrid"]
    assignments: List[Dict]
    explanation: str
    raw_response: Optional[str] = None  # For debugging


def build_meal_requests(
    data: PlannerData,
    days: int = 1,
    meals: List[MealName] | None = None,
    user_ids: Optional[List[str]] = None,
) -> List[MealRequest]:
    """
    Construct MealRequest objects from profile table for the given days and meals.
    """
    if meals is None:
        meals = ["breakfast", "lunch", "dinner"]

    profiles = data.profiles_raw.copy()
    if user_ids is not None:
        profiles = profiles[profiles["user_id"].isin(user_ids)].copy()
        # If no profiles found, use all profiles as fallback
        if profiles.empty:
            profiles = data.profiles_raw.copy()

    requests: List[MealRequest] = []
    for _, row in profiles.iterrows():
        uid = row["user_id"]
        for d in range(days):
            for meal in meals:
                col = f"{meal}_calories"
                if col not in row or pd.isna(row[col]):
                    continue
                cal_value = row[col]
                if cal_value is None:
                    continue
                target = float(cal_value)
                requests.append(MealRequest(user_id=f"{uid}_D{d+1}", meal=meal, target_calories=target))
    return requests


def filter_candidates_for_meal(
    data: PlannerData,
    meal: MealName,
    strict_pantry: bool = True,
) -> pd.DataFrame:
    """
    Filter recipes for a given meal type, and if strict_pantry is True,
    only keep recipes whose ingredients are fully available in the pantry.
    """
    r = data.recipes_raw.copy()
    if "meal_type" in r.columns:
        r = r[r["meal_type"].str.lower() == meal.lower()]

    if not strict_pantry:
        return r

    # Strict pantry: require that every ingredient is present in pantry
    pantry_ings = set(data.pantry["ingredient"].str.lower())
    def has_all_ingredients(row):
        from .data_utils import _safe_list_split  # local import
        ings = _safe_list_split(row.get("ingredients", ""))
        return all(str(i).strip().lower() in pantry_ings for i in ings if str(i).strip())

    mask = r.apply(has_all_ingredients, axis=1)
    return r[mask]


def greedy_planner(
    data: PlannerData,
    meal_requests: List[MealRequest],
    strict_pantry: bool = True,
    delta_calories: float = 50.0,
) -> PlanResult:
    """
    A simple greedy planner:
    - For each (user_id, meal) in meal_requests, pick the single recipe of that meal_type
      whose calories are closest to the target and is feasible under current pantry stock.
    - Deduct ingredient usage from pantry as we go (so earlier assignments affect later ones).
    """
    # Work on copies
    pantry = data.pantry.copy().set_index("ingredient")
    pantry_qty = pantry["qty"].to_dict()

    assignments: List[Dict] = []

    from .data_utils import build_recipe_ingredient_table, load_synonyms, load_unit_conversions, build_synonym_dict, build_unit_dict, canonicalize_name, convert_quantity

    long_df = data.recipes_long.copy()

    for req in meal_requests:
        candidates = filter_candidates_for_meal(data, req.meal, strict_pantry=False)
        if candidates.empty:
            assignments.append({
                "user_id": req.user_id,
                "meal": req.meal,
                "recipe_id": None,
                "recipe_name": None,
                "calories": None,
                "status": "no_candidates",
                "reason": "No recipes available for this meal type.",
            })
            continue

        # Score by absolute calorie deviation
        candidates = candidates.copy()
        candidates["calorie_diff"] = (candidates["calories"] - req.target_calories).abs()
        candidates = candidates.sort_values("calorie_diff")

        chosen = None
        for _, cand in candidates.iterrows():
            rid = cand["recipe_id"]
            ing_rows = long_df[long_df["recipe_id"] == rid]
            feasible = True
            needed: Dict[str, float] = {}
            for _, ir in ing_rows.iterrows():
                ing = str(ir["ingredient"]).strip().lower()
                qty_needed = float(ir["qty"])
                if qty_needed <= 0:
                    continue
                qty_available = pantry_qty.get(ing, 0.0)
                if qty_available + 1e-9 < qty_needed:
                    feasible = False
                    break
                needed[ing] = qty_needed

            if not feasible:
                continue

            # Deduct from pantry and accept
            for ing, q in needed.items():
                pantry_qty[ing] = pantry_qty.get(ing, 0.0) - q
            chosen = cand
            break

        if chosen is None:
            assignments.append({
                "user_id": req.user_id,
                "meal": req.meal,
                "recipe_id": None,
                "recipe_name": None,
                "calories": None,
                "status": "infeasible_under_pantry",
                "reason": "All candidate recipes exceed pantry stock.",
            })
        else:
            status = "ok"
            if abs(chosen["calories"] - req.target_calories) > delta_calories:
                status = "calorie_off"
            assignments.append({
                "user_id": req.user_id,
                "meal": req.meal,
                "recipe_id": int(chosen["recipe_id"]),
                "recipe_name": chosen["recipe_name"],
                "calories": float(chosen["calories"]),
                "status": status,
                "reason": f"Greedy choice with |delta_cal|={abs(chosen['calories']-req.target_calories):.1f}.",
            })

    explanation = (
        "Greedy planner: for each requested (user, meal), picked the pantry-feasible recipe "
        "whose calories were closest to the target, deducting ingredient usage from pantry as we go."
    )
    return PlanResult(mode="greedy", assignments=assignments, explanation=explanation)


def llm_only_planner(
    data: PlannerData,
    meal_requests: List[MealRequest],
) -> PlanResult:
    """
    LLM-only meal planner using Gemini API.

    This function uses the Gemini API to suggest recipes based on the user's
    available pantry ingredients. It's flexible and can suggest creative meals
    even when exact recipes aren't in the database.

    Args:
        data: PlannerData with pantry and profile information
        meal_requests: List of meal requests with calorie targets

    Returns:
        PlanResult with LLM-suggested meal assignments
    """
    from .llm_planner import llm_suggest_recipes

    return llm_suggest_recipes(data, meal_requests)
