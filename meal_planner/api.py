
"""
FastAPI backend for the pantry-only multi-user meal planner.

Exposes:
  - POST /plan: returns a full plan + metrics + explanation
  - POST /validate: returns only metrics + status + explanation

This aligns with the backend design described in the project proposal.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Literal

from fastapi import FastAPI
from pydantic import BaseModel

from .data_utils import get_data, PlannerData
from .planners import build_meal_requests, greedy_planner, llm_only_planner, MealRequest
from .milp_model import solve_milp, MilpConfig
from .metrics import summarize_metrics
from .chat_intent import simple_intent_parser


app = FastAPI(title="Pantry Meal Planner API")


class PlanRequest(BaseModel):
    chat_text: Optional[str] = None
    mode: Literal["llm_only", "greedy", "hybrid"] = "hybrid"
    strict_pantry: bool = True
    delta_calories: float = 50.0
    days: int = 1
    meals: Optional[List[str]] = None
    user_ids: Optional[List[str]] = None


class PlanResponse(BaseModel):
    status: str
    mode: str
    plan: List[Dict[str, Any]]
    metrics: Dict[str, Any]
    explanation: str


class ValidateResponse(BaseModel):
    status: str
    mode: str
    metrics: Dict[str, Any]
    explanation: str


def _run_planner(
    req: PlanRequest,
    data: PlannerData,
) -> tuple[str, List[MealRequest], Dict]:
    """
    Internal helper to interpret PlanRequest, optionally using the intent parser.
    Returns (mode, meal_requests, params_info).
    """
    if req.chat_text:
        params, intent_expl = simple_intent_parser(req.chat_text, data)
        days = params["days"]
        meals = params["meals"]
        strict_pantry = params["strict_pantry"]
        mode = params["mode"]
        meal_requests = params["meal_requests"]
        extra_expl = intent_expl
    else:
        days = req.days
        meals = req.meals or ["breakfast", "lunch", "dinner"]
        strict_pantry = req.strict_pantry
        mode = req.mode
        meal_requests = build_meal_requests(data, days=days, meals=meals, user_ids=req.user_ids)
        extra_expl = (
            f"Built {len(meal_requests)} meal requests directly from profiles: "
            f"days={days}, meals={meals}, strict_pantry={strict_pantry}, mode={mode}."
        )

    params_info = {
        "days": days,
        "meals": meals,
        "strict_pantry": strict_pantry,
        "mode": mode,
        "extra_expl": extra_expl,
    }
    return mode, meal_requests, params_info


@app.post("/plan", response_model=PlanResponse)
def plan(req: PlanRequest) -> PlanResponse:
    data = get_data()
    mode, meal_requests, params_info = _run_planner(req, data)

    # Dispatch to planners
    if mode == "llm_only":
        plan_result = llm_only_planner(data, meal_requests)
    elif mode == "greedy":
        plan_result = greedy_planner(data, meal_requests, strict_pantry=params_info["strict_pantry"], delta_calories=req.delta_calories)
    else:
        cfg = MilpConfig(
            mode="strict" if params_info["strict_pantry"] else "soft",
            delta_calories=req.delta_calories,
        )
        plan_result = solve_milp(data, meal_requests, cfg)

    metrics = summarize_metrics(mode, data, meal_requests, plan_result)
    explanation = (
        params_info["extra_expl"]
        + " "
        + plan_result.explanation
    )
    status = "ok" if plan_result.assignments else "no_plan"

    return PlanResponse(
        status=status,
        mode=mode,
        plan=plan_result.assignments,
        metrics=metrics,
        explanation=explanation,
    )


@app.post("/validate", response_model=ValidateResponse)
def validate(req: PlanRequest) -> ValidateResponse:
    """
    Same planning pipeline as /plan, but only returns metrics (no full plan).
    This is useful for running experiments or quick feasibility checks.
    """
    data = get_data()
    mode, meal_requests, params_info = _run_planner(req, data)

    if mode == "llm_only":
        plan_result = llm_only_planner(data, meal_requests)
    elif mode == "greedy":
        plan_result = greedy_planner(data, meal_requests, strict_pantry=params_info["strict_pantry"], delta_calories=req.delta_calories)
    else:
        cfg = MilpConfig(
            mode="strict" if params_info["strict_pantry"] else "soft",
            delta_calories=req.delta_calories,
        )
        plan_result = solve_milp(data, meal_requests, cfg)

    metrics = summarize_metrics(mode, data, meal_requests, plan_result)
    explanation = (
        "Validation-only call. "
        + params_info["extra_expl"]
        + " "
        + plan_result.explanation
    )
    status = "ok" if plan_result.assignments else "no_plan"

    return ValidateResponse(
        status=status,
        mode=mode,
        metrics=metrics,
        explanation=explanation,
    )
