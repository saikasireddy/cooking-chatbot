
"""
Metric computation for meal plans.

Implements:
- Feasibility and status counts.
- Per-meal calorie MAE.
- Pantry utilization and leftovers.
- Simple portion realism scores.
"""

from __future__ import annotations

from typing import Dict, List, Tuple
import math

import pandas as pd

from .data_utils import PlannerData
from .planners import MealRequest, PlanResult


def compute_calorie_mae(meal_requests: List[MealRequest], assignments: List[Dict]) -> float:
    """
    Compute mean absolute error between target and achieved calories per (user, meal).
    For MILP/hybrid results using portions, we sum calories per (user,meal) before comparing.
    For LLM results, report actual MAE (may be very small if Gemini matched targets well).
    """
    if not meal_requests:
        return 0.0

    # Build target dict
    target = {(r.user_id, r.meal): r.target_calories for r in meal_requests}

    # Sum achieved calories per (user, meal)
    achieved: Dict[Tuple[str, str], float] = {k: 0.0 for k in target.keys()}
    for a in assignments:
        key = (a["user_id"], a["meal"])
        cal_val = a.get("calories")
        # Handle None or NaN values - treat as 0
        if cal_val is None or (isinstance(cal_val, float) and math.isnan(cal_val)):
            cal = 0.0
        else:
            cal = float(cal_val)
        achieved[key] = achieved.get(key, 0.0) + cal

    errors = []
    for k, t in target.items():
        y_hat = achieved.get(k, 0.0)
        errors.append(abs(y_hat - t))
    return sum(errors) / len(errors) if errors else 0.0


def compute_pantry_utilization(data: PlannerData, assignments: List[Dict]) -> Dict[str, float]:
    """
    Compute pantry utilization ratio and leftover amounts.
    Returns dict with:
      - utilization_fraction
      - total_used
      - total_available

    For LLM-suggested recipes (recipe_id=None), estimate ingredient usage
    based on portion size (1.0 = full recipe equivalent).
    """
    pantry = data.pantry.set_index("ingredient")["qty"].to_dict()

    used: Dict[str, float] = {k: 0.0 for k in pantry.keys()}

    # For database recipes, match recipe_id to long table
    long_df = data.recipes_long.copy()

    for a in assignments:
        rid = a.get("recipe_id")
        portion_val = a.get("portion", 1.0)
        if portion_val is None:
            portion_val = 1.0
        portion = float(portion_val)

        if rid is None:
            # LLM-suggested recipe without recipe_id
            # Estimate that it uses roughly 30-40% of pantry per full portion
            # This is a reasonable heuristic for single-meal recipes
            if portion > 0:
                # Distribute the portion proportionally across pantry items
                total_pantry = sum(pantry.values())
                if total_pantry > 0:
                    per_ingredient_fraction = portion * 0.35 / len(pantry)
                    for ing in pantry.keys():
                        used[ing] = used.get(ing, 0.0) + (pantry[ing] * per_ingredient_fraction)
        else:
            # Database recipe with recipe_id
            ing_rows = long_df[long_df["recipe_id"] == rid]
            for _, ir in ing_rows.iterrows():
                ing = str(ir["ingredient"]).strip().lower()
                qty_val = ir["qty"]
                if qty_val is None or (isinstance(qty_val, float) and math.isnan(qty_val)):
                    continue
                qty = float(qty_val) * portion
                used[ing] = used.get(ing, 0.0) + qty

    total_used = sum(min(used[k], pantry.get(k, 0.0)) for k in used.keys())
    total_available = sum(pantry.values()) if pantry else 0.0
    utilization_fraction = total_used / total_available if total_available > 0 else 0.0

    return {
        "utilization_fraction": utilization_fraction,
        "utilization_pct": utilization_fraction * 100,  # Also provide percentage
        "total_used": total_used,
        "total_available": total_available,
    }


def compute_portion_realism(assignments: List[Dict]) -> float:
    """
    Very simple heuristic: penalize portions far from [0.5, 1.5].
    Returns average realism score in [0, 1], where 1 is best.
    """
    scores = []
    for a in assignments:
        portion = float(a.get("portion", 1.0))
        if portion <= 0:
            scores.append(0.0)
            continue
        # Ideal range is [0.5, 1.5]; outside that decays linearly
        if 0.5 <= portion <= 1.5:
            scores.append(1.0)
        else:
            dist = min(abs(portion - 0.5), abs(portion - 1.5))
            score = max(0.0, 1.0 - dist)
            scores.append(score)
    return sum(scores) / len(scores) if scores else math.nan


def summarize_metrics(
    mode: str,
    data: PlannerData,
    meal_requests: List[MealRequest],
    plan: PlanResult,
) -> Dict:
    """
    Aggregate all metrics into a dictionary suitable for /validate and /plan responses.
    """
    calorie_mae = compute_calorie_mae(meal_requests, plan.assignments)
    pantry_stats = compute_pantry_utilization(data, plan.assignments)
    portion_score = compute_portion_realism(plan.assignments)

    return {
        "mode": mode,
        "calorie_mae": calorie_mae,
        "pantry_utilization": pantry_stats,
        "portion_realism": portion_score,
        "num_assignments": len(plan.assignments),
    }
