"""
User profile management API routes.
Handles profile creation, retrieval, and updates.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from loguru import logger

from db.database import get_db
from db.models import User, UserProfile
from auth.schemas import UserProfileCreate, UserProfileResponse
from auth.dependencies import get_current_user


router = APIRouter(prefix="/profile", tags=["Profile"])


def calculate_calorie_targets(
    age: int,
    sex: str,
    height_cm: float,
    weight_kg: float,
    activity_level: str,
    goal: str
) -> dict:
    """
    Calculate calorie targets based on biometric data and activity level.
    Uses Harris-Benedict formula with activity multipliers.

    Args:
        age: Age in years
        sex: 'M' or 'F'
        height_cm: Height in centimeters
        weight_kg: Weight in kilograms
        activity_level: 'low', 'moderate', or 'high'
        goal: 'lose', 'maintain', or 'gain'

    Returns:
        Dictionary with breakfast, lunch, dinner calorie targets
    """
    # Harris-Benedict BMR calculation
    if sex.upper() == 'M':
        bmr = 88.362 + (13.397 * weight_kg) + (4.799 * height_cm) - (5.677 * age)
    else:
        bmr = 447.593 + (9.247 * weight_kg) + (3.098 * height_cm) - (4.330 * age)

    # Activity multiplier
    activity_multipliers = {
        'low': 1.2,
        'moderate': 1.55,
        'high': 1.9
    }
    activity_multiplier = activity_multipliers.get(activity_level.lower(), 1.55)

    # Total daily energy expenditure
    tdee = bmr * activity_multiplier

    # Adjust for goal
    if goal.lower() == 'lose':
        tdee *= 0.85  # 15% deficit
    elif goal.lower() == 'gain':
        tdee *= 1.10  # 10% surplus

    # Split into meals (40-30-30)
    return {
        "breakfast_calories": round(tdee * 0.30),
        "lunch_calories": round(tdee * 0.40),
        "dinner_calories": round(tdee * 0.30)
    }


@router.get("", response_model=UserProfileResponse)
def get_user_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get current user's profile.

    Args:
        current_user: Authenticated user
        db: Database session

    Returns:
        User profile information

    Raises:
        HTTPException: If profile not found
    """
    try:
        profile = db.query(UserProfile).filter(
            UserProfile.user_id == current_user.id
        ).first()

        if not profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Profile not found"
            )

        logger.info(f"Retrieved profile for user {current_user.id}")
        return profile

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving profile: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve profile"
        )


@router.put("", response_model=UserProfileResponse)
def update_user_profile(
    profile_data: UserProfileCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update current user's profile.

    Args:
        profile_data: Profile data to update
        current_user: Authenticated user
        db: Database session

    Returns:
        Updated user profile

    Raises:
        HTTPException: If profile not found or update fails
    """
    try:
        profile = db.query(UserProfile).filter(
            UserProfile.user_id == current_user.id
        ).first()

        if not profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Profile not found"
            )

        # Update only provided fields
        for field, value in profile_data.dict(exclude_unset=True).items():
            setattr(profile, field, value)

        db.commit()
        db.refresh(profile)

        logger.info(f"Updated profile for user {current_user.id}")
        return profile

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating profile: {e}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update profile"
        )


@router.post("/calculate-targets")
def calculate_targets(
    age: int,
    sex: str,
    height_cm: float,
    weight_kg: float,
    activity_level: str,
    goal: str
):
    """
    Calculate recommended calorie targets based on biometric data.

    Args:
        age: Age in years
        sex: 'M' or 'F'
        height_cm: Height in centimeters
        weight_kg: Weight in kilograms
        activity_level: 'low', 'moderate', or 'high'
        goal: 'lose', 'maintain', or 'gain'

    Returns:
        Dictionary with calculated breakfast, lunch, dinner targets

    Raises:
        HTTPException: If calculation fails
    """
    try:
        targets = calculate_calorie_targets(
            age=age,
            sex=sex,
            height_cm=height_cm,
            weight_kg=weight_kg,
            activity_level=activity_level,
            goal=goal
        )

        logger.info(f"Calculated targets: {targets}")
        return targets

    except Exception as e:
        logger.error(f"Error calculating targets: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to calculate calorie targets"
        )
