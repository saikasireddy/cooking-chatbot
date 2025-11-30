
"""
MILP model for the pantry-only multi-user meal planner.

Implements:
- Portion variables x_(user,meal,recipe) in [0, 1] (0 = not used, 1 = full recipe).
- Calorie constraints with +/- delta tolerance around per-meal targets.
- Pantry constraints (strict vs soft modes).
- Simple objective combining calorie deviation and total portions.

This is a simplified but representative implementation of the formulation
described in the project proposal.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple, Literal

import pandas as pd
from pulp import LpProblem, LpVariable, LpMinimize, lpSum, LpStatus, value
from loguru import logger

from .data_utils import PlannerData
from .planners import MealRequest, PlanResult


@dataclass
class MilpConfig:
    mode: Literal["strict", "soft"] = "strict"
    delta_calories: float = 50.0
    penalty_pantry_violation: float = 10.0


def build_candidate_table(data: PlannerData, meal_requests: List[MealRequest]) -> pd.DataFrame:
    """
    Build a candidate table with multi-index (user_id, meal, recipe_id) and columns:
    - calories
    - ingredient
    - qty

    Args:
        data: PlannerData with recipes and ingredients
        meal_requests: List of meal requests

    Returns:
        DataFrame with candidate recipes

    Raises:
        ValueError: If required columns are missing
    """
    try:
        # Validate data
        if data.recipes_raw.empty:
            logger.warning("No recipes available for candidate table")
            return pd.DataFrame()

        if data.recipes_long.empty:
            logger.warning("No recipe ingredients available")
            return pd.DataFrame()

        r = data.recipes_raw.copy()
        long_df = data.recipes_long.copy()

        # Validate required columns
        required_recipe_cols = ["recipe_id", "recipe_name", "calories"]
        missing_cols = set(required_recipe_cols) - set(r.columns)
        if missing_cols:
            raise ValueError(f"Missing required recipe columns: {missing_cols}")

        required_ing_cols = ["recipe_id", "ingredient", "qty", "unit"]
        missing_ing_cols = set(required_ing_cols) - set(long_df.columns)
        if missing_ing_cols:
            raise ValueError(f"Missing required ingredient columns: {missing_ing_cols}")

        rows = []
        for req in meal_requests:
            meal_recipes = r
            if "meal_type" in r.columns:
                meal_recipes = r[r["meal_type"].str.lower() == req.meal.lower()]

            if meal_recipes.empty:
                logger.warning(f"No recipes found for meal type: {req.meal}")
                continue

            for _, rec in meal_recipes.iterrows():
                try:
                    rid = rec["recipe_id"]
                    ing_rows = long_df[long_df["recipe_id"] == rid]

                    if ing_rows.empty:
                        logger.debug(f"No ingredients found for recipe {rid}")
                        continue

                    for _, ir in ing_rows.iterrows():
                        rows.append({
                            "user_meal": f"{req.user_id}|{req.meal}",
                            "user_id": req.user_id,
                            "meal": req.meal,
                            "recipe_id": rid,
                            "recipe_name": str(rec["recipe_name"]),
                            "ingredient": str(ir["ingredient"]),
                            "qty": float(ir["qty"]),
                            "unit": str(ir["unit"]),
                            "calories": float(rec["calories"]),
                            "target_calories": float(req.target_calories),
                        })
                except (KeyError, ValueError, TypeError) as e:
                    logger.error(f"Error processing recipe {rid}: {e}")
                    continue

        if not rows:
            logger.warning("No valid candidate rows generated")

        return pd.DataFrame(rows)

    except Exception as e:
        logger.error(f"Failed to build candidate table: {e}", exc_info=True)
        raise


def solve_milp(
    data: PlannerData,
    meal_requests: List[MealRequest],
    cfg: MilpConfig,
) -> PlanResult:
    """
    Solve meal planning problem using MILP optimization.

    Args:
        data: PlannerData with recipes and pantry
        meal_requests: List of meal requests with calorie targets
        cfg: MILP configuration (strict/soft mode, penalties)

    Returns:
        PlanResult with assignments and explanation

    Raises:
        Exception: If solver fails catastrophically
    """
    try:
        logger.info(f"Starting MILP solver with {len(meal_requests)} meal requests, mode={cfg.mode}")

        cand = build_candidate_table(data, meal_requests)
        if cand.empty:
            logger.warning("No candidate recipes available for MILP")
            return PlanResult(
                mode="hybrid",
                assignments=[],
                explanation="MILP: No candidate recipes for given meals; nothing solved.",
            )

        logger.info(f"Built candidate table with {len(cand)} rows")

        # Validate pantry data
        if data.pantry.empty:
            logger.warning("Pantry is empty, MILP will use soft constraints")

        if "ingredient" not in data.pantry.columns or "qty" not in data.pantry.columns:
            raise ValueError("Pantry must have 'ingredient' and 'qty' columns")

        pantry = data.pantry.set_index("ingredient")["qty"].to_dict()

        # Define MILP
        prob = LpProblem("PantryMealPlanner", LpMinimize)

        # Decision vars x[(u, m, r)] in [0,1], representing fraction of recipe used
        x = {}
        for _, row in cand.iterrows():
            key = (row["user_id"], row["meal"], row["recipe_id"])
            if key not in x:
                x[key] = LpVariable(f"x_{row['user_id']}_{row['meal']}_{row['recipe_id']}", lowBound=0, upBound=1)

        # Slack vars for calorie deviation
        dev_pos = {}
        dev_neg = {}
        for req in meal_requests:
            key = (req.user_id, req.meal)
            dev_pos[key] = LpVariable(f"dev_pos_{req.user_id}_{req.meal}", lowBound=0)
            dev_neg[key] = LpVariable(f"dev_neg_{req.user_id}_{req.meal}", lowBound=0)

        # Slack vars for pantry violation (only used in soft mode)
        pantry_violation = {}
        if cfg.mode == "soft":
            for ing in pantry.keys():
                pantry_violation[ing] = LpVariable(f"pv_{ing}", lowBound=0)

        # Calorie constraints
        for req in meal_requests:
            key_um = (req.user_id, req.meal)
            relevant = cand[(cand["user_id"] == req.user_id) & (cand["meal"] == req.meal)]
            prob += (
                lpSum(x[(row["user_id"], row["meal"], row["recipe_id"])] * row["calories"] for _, row in relevant.iterrows())
                + dev_neg[key_um]
                - dev_pos[key_um]
                == req.target_calories
            ), f"calorie_balance_{req.user_id}_{req.meal}"

            # Optional: bounding deviations loosely (not strictly necessary)
            prob += dev_pos[key_um] <= cfg.delta_calories * 5
            prob += dev_neg[key_um] <= cfg.delta_calories * 5

        # Pantry constraints
        for ing, qty_available in pantry.items():
            used_expr = lpSum(
                x[(row["user_id"], row["meal"], row["recipe_id"])] * row["qty"]
                for _, row in cand[cand["ingredient"] == ing].iterrows()
            )
            if cfg.mode == "strict":
                prob += used_expr <= qty_available, f"pantry_{ing}"
            else:
                # soft: allow violation, penalize it
                pv = pantry_violation[ing]
                prob += used_expr <= qty_available + pv, f"pantry_soft_{ing}"

        # Objective: minimize sum of absolute calorie deviations + small penalty on total portions + pantry violations
        obj_terms = []
        for req in meal_requests:
            key_um = (req.user_id, req.meal)
            obj_terms.append(dev_pos[key_um] + dev_neg[key_um])

        # Small regularization on using too many recipes
        for key, var in x.items():
            obj_terms.append(0.01 * var)

        if cfg.mode == "soft":
            for ing, pv in pantry_violation.items():
                obj_terms.append(cfg.penalty_pantry_violation * pv)

        prob += lpSum(obj_terms)

        # Solve the problem
        logger.info("Solving MILP problem...")
        status = prob.solve()
        status_str = LpStatus.get(prob.status, "UNKNOWN")
        logger.info(f"MILP solver finished with status: {status_str}")

        assignments: List[Dict] = []
        if status_str not in ("Optimal", "Feasible"):
            logger.warning(f"MILP solver returned non-optimal status: {status_str}")
            explanation = f"MILP status: {status_str}. No feasible assignment found."
            return PlanResult(mode="hybrid", assignments=[], explanation=explanation)

        # Extract solution
        logger.info("Extracting solution from MILP...")
        for req in meal_requests:
            try:
                user_meal_cand = cand[(cand["user_id"] == req.user_id) & (cand["meal"] == req.meal)]

                # Get unique recipes only (one row per recipe_id) to avoid duplicates
                unique_recipes = user_meal_cand[["user_id", "meal", "recipe_id", "recipe_name", "calories"]].drop_duplicates(subset=["recipe_id"])

                for _, row in unique_recipes.iterrows():
                    try:
                        key = (row["user_id"], row["meal"], row["recipe_id"])

                        if key not in x:
                            logger.warning(f"Variable key {key} not found in solution")
                            continue

                        val = x[key].value()
                        if val is None or val <= 1e-6:
                            continue

                        assignments.append({
                            "user_id": str(req.user_id),
                            "meal": str(req.meal),
                            "recipe_id": int(row["recipe_id"]),
                            "recipe_name": str(row["recipe_name"]),
                            "portion": float(val),
                            "calories": float(row["calories"] * val),
                        })
                    except (KeyError, ValueError, TypeError) as e:
                        logger.error(f"Error extracting solution for key {key}: {e}")
                        continue

            except Exception as e:
                logger.error(f"Error processing meal request for {req.user_id}, {req.meal}: {e}")
                continue

        logger.info(f"Extracted {len(assignments)} assignments from MILP solution")

        explanation = (
            f"MILP hybrid planner solved with status={status_str}. "
            "Portion variables x_(user,meal,recipe) in [0,1] were used to match per-meal calorie "
            "targets within +/- delta with pantry constraints in "
            f"'{cfg.mode}' mode."
        )
        return PlanResult(mode="hybrid", assignments=assignments, explanation=explanation)

    except KeyError as e:
        logger.error(f"KeyError in MILP solver: {e}", exc_info=True)
        return PlanResult(
            mode="hybrid",
            assignments=[],
            explanation=f"MILP solver failed with KeyError: {e}"
        )
    except Exception as e:
        logger.error(f"MILP solver failed catastrophically: {e}", exc_info=True)
        raise
