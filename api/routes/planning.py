"""
Meal planning API routes.
Handles meal plan generation and validation using greedy, MILP, and LLM-based planners.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from loguru import logger

from db.database import get_db
from db.models import User, MealPlan
from auth.dependencies import get_current_user
from meal_planner.data_utils import get_data
from meal_planner.planners import build_meal_requests, greedy_planner, llm_only_planner, MealRequest
from meal_planner.milp_model import solve_milp, MilpConfig
from meal_planner.metrics import summarize_metrics


router = APIRouter(prefix="/planning", tags=["Meal Planning"])


class PlanRequest(BaseModel):
    """Request schema for meal planning."""
    mode: str = Field("hybrid", pattern="^(llm_only|greedy|hybrid)$")
    strict_pantry: bool = False  # Default to flexible mode for more variety
    delta_calories: float = Field(50.0, gt=0, le=500)
    days: int = Field(1, ge=1, le=14)
    meals: Optional[List[str]] = Field(None, example=["breakfast", "lunch", "dinner"])


class PlanResponse(BaseModel):
    """Response schema for meal planning."""
    status: str
    mode: str
    plan: List[Dict[str, Any]]
    metrics: Dict[str, Any]
    explanation: str


class ValidateResponse(BaseModel):
    """Response schema for plan validation."""
    status: str
    mode: str
    metrics: Dict[str, Any]
    explanation: str


@router.post("/plan", response_model=PlanResponse)
def create_meal_plan(
    request: PlanRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Generate a meal plan for the current user.

    Args:
        request: Planning configuration
        current_user: Authenticated user
        db: Database session

    Returns:
        Meal plan with assignments and metrics

    Raises:
        HTTPException: If planning fails
    """
    try:
        logger.info(f"Creating meal plan for user {current_user.id}, mode={request.mode}")

        # Load planner data with user-specific pantry and profile from database
        data = get_data(user_id=current_user.id, db=db)

        # Build meal requests based on user profile
        meals = request.meals or ["breakfast", "lunch", "dinner"]
        meal_requests = build_meal_requests(
            data,
            days=request.days,
            meals=meals,
            user_ids=[f"user_{current_user.id}"]
        )

        if not meal_requests:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No meal requests could be generated. Please set up your profile first."
            )

        # Run appropriate planner
        if request.mode == "greedy":
            logger.info(f"Running greedy planner with {len(meal_requests)} requests")
            plan_result = greedy_planner(
                data,
                meal_requests,
                strict_pantry=request.strict_pantry,
                delta_calories=request.delta_calories
            )
            logger.info(f"Greedy result: {len(plan_result.assignments)} assignments")
        elif request.mode == "hybrid":
            cfg = MilpConfig(
                mode="strict" if request.strict_pantry else "soft",
                delta_calories=request.delta_calories
            )
            plan_result = solve_milp(data, meal_requests, cfg)
        else:  # llm_only
            logger.info(f"Running LLM-based planner with {len(meal_requests)} requests")
            plan_result = llm_only_planner(data, meal_requests)
            logger.info(f"LLM result: {len(plan_result.assignments)} assignments")

        # Compute metrics
        logger.info(f"Computing metrics for {len(plan_result.assignments)} assignments")
        metrics = summarize_metrics(request.mode, data, meal_requests, plan_result)
        logger.info(f"Metrics computed: {metrics}")

        # Save meal plan to database
        meal_plan_record = MealPlan(
            user_id=current_user.id,
            mode=request.mode,
            days=request.days,
            plan_data={"assignments": plan_result.assignments},
            calorie_mae=metrics.get("calorie_mae"),
            pantry_utilization=metrics.get("pantry_utilization", {}).get("utilization_pct"),
            portion_realism=metrics.get("portion_realism")
        )
        db.add(meal_plan_record)
        db.commit()

        logger.info(f"Meal plan created successfully for user {current_user.id}, plan_id={meal_plan_record.id}")

        status_value = "ok" if plan_result.assignments else "no_plan"

        return PlanResponse(
            status=status_value,
            mode=plan_result.mode,
            plan=plan_result.assignments,
            metrics=metrics,
            explanation=plan_result.explanation
        )

    except HTTPException:
        raise
    except Exception as e:
        import traceback
        logger.error(f"Meal planning failed for user {current_user.id}: {e}", exc_info=True)
        tb_str = traceback.format_exc()
        logger.error(f"Full traceback:\n{tb_str}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Meal planning failed: {str(e)}"
        )


@router.post("/validate", response_model=ValidateResponse)
def validate_meal_plan(
    request: PlanRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Validate a meal planning configuration without saving.

    Args:
        request: Planning configuration
        current_user: Authenticated user
        db: Database session

    Returns:
        Validation metrics and status
    """
    try:
        logger.info(f"Validating meal plan for user {current_user.id}")

        # Load planner data
        data = get_data()

        # Build meal requests
        meals = request.meals or ["breakfast", "lunch", "dinner"]
        meal_requests = build_meal_requests(
            data,
            days=request.days,
            meals=meals,
            user_ids=[f"user_{current_user.id}"]
        )

        if not meal_requests:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No meal requests could be generated"
            )

        # Run planner (same logic as /plan but don't save)
        if request.mode == "greedy":
            plan_result = greedy_planner(
                data,
                meal_requests,
                strict_pantry=request.strict_pantry,
                delta_calories=request.delta_calories
            )
        elif request.mode == "hybrid":
            cfg = MilpConfig(
                mode="strict" if request.strict_pantry else "soft",
                delta_calories=request.delta_calories
            )
            plan_result = solve_milp(data, meal_requests, cfg)
        else:
            plan_result = greedy_planner(data, meal_requests, strict_pantry=False)
            plan_result.mode = "llm_only"

        # Compute metrics
        metrics = summarize_metrics(request.mode, data, meal_requests, plan_result)

        status_value = "ok" if plan_result.assignments else "no_plan"

        return ValidateResponse(
            status=status_value,
            mode=plan_result.mode,
            metrics=metrics,
            explanation=plan_result.explanation
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Validation failed for user {current_user.id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Validation failed: {str(e)}"
        )


@router.get("/history")
def get_meal_plan_history(
    limit: int = 10,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get user's meal plan history.

    Args:
        limit: Maximum number of plans to return
        current_user: Authenticated user
        db: Database session

    Returns:
        List of previous meal plans
    """
    try:
        plans = db.query(MealPlan).filter(
            MealPlan.user_id == current_user.id
        ).order_by(MealPlan.created_at.desc()).limit(limit).all()

        return {
            "total": len(plans),
            "plans": [
                {
                    "id": plan.id,
                    "mode": plan.mode,
                    "days": plan.days,
                    "created_at": plan.created_at.isoformat(),
                    "calorie_mae": plan.calorie_mae,
                    "pantry_utilization": plan.pantry_utilization,
                    "plan_data": plan.plan_data  # Include full plan data
                }
                for plan in plans
            ]
        }

    except Exception as e:
        logger.error(f"Failed to fetch meal plan history: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch history"
        )


@router.delete("/history", status_code=status.HTTP_204_NO_CONTENT)
def delete_meal_plan_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete all meal plan history for the current user.

    Args:
        current_user: Authenticated user
        db: Database session

    Returns:
        No content on success

    Raises:
        HTTPException: If deletion fails
    """
    try:
        # Delete all meal plans for the user
        deleted_count = db.query(MealPlan).filter(
            MealPlan.user_id == current_user.id
        ).delete()

        db.commit()

        logger.info(f"Deleted {deleted_count} meal plan(s) for user {current_user.id}")

        return None

    except Exception as e:
        db.rollback()
        logger.error(f"Failed to delete meal plan history for user {current_user.id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete history: {str(e)}"
        )
