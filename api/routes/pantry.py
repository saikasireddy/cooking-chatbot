"""
User pantry management API routes.
Handles pantry item creation, retrieval, update, and deletion.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from loguru import logger

from db.database import get_db
from db.models import User, UserPantry
from auth.schemas import PantryItemCreate, PantryItemResponse
from auth.dependencies import get_current_user


router = APIRouter(prefix="/pantry", tags=["Pantry"])


@router.get("", response_model=List[PantryItemResponse])
def get_pantry(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get all pantry items for current user.

    Args:
        current_user: Authenticated user
        db: Database session

    Returns:
        List of pantry items
    """
    try:
        pantry_items = db.query(UserPantry).filter(
            UserPantry.user_id == current_user.id
        ).all()

        logger.info(f"Retrieved {len(pantry_items)} pantry items for user {current_user.id}")
        return pantry_items

    except Exception as e:
        logger.error(f"Error retrieving pantry: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve pantry"
        )


@router.post("", response_model=PantryItemResponse, status_code=status.HTTP_201_CREATED)
def add_pantry_item(
    item_data: PantryItemCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Add a single item to user's pantry.

    Args:
        item_data: Pantry item data (ingredient, quantity, unit)
        current_user: Authenticated user
        db: Database session

    Returns:
        Created pantry item

    Raises:
        HTTPException: If creation fails
    """
    try:
        new_item = UserPantry(
            user_id=current_user.id,
            ingredient=item_data.ingredient,
            quantity=item_data.quantity,
            unit=item_data.unit
        )

        db.add(new_item)
        db.commit()
        db.refresh(new_item)

        logger.info(f"Added pantry item for user {current_user.id}: {item_data.ingredient}")
        return new_item

    except Exception as e:
        logger.error(f"Error adding pantry item: {e}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to add pantry item"
        )


@router.post("/bulk", response_model=List[PantryItemResponse], status_code=status.HTTP_201_CREATED)
def add_bulk_pantry_items(
    items: List[PantryItemCreate],
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Add multiple items to user's pantry.

    Args:
        items: List of pantry items
        current_user: Authenticated user
        db: Database session

    Returns:
        List of created pantry items

    Raises:
        HTTPException: If creation fails
    """
    try:
        created_items = []

        for item_data in items:
            new_item = UserPantry(
                user_id=current_user.id,
                ingredient=item_data.ingredient,
                quantity=item_data.quantity,
                unit=item_data.unit
            )
            db.add(new_item)
            created_items.append(new_item)

        db.commit()

        # Refresh all items to get IDs
        for item in created_items:
            db.refresh(item)

        logger.info(f"Added {len(created_items)} pantry items for user {current_user.id}")
        return created_items

    except Exception as e:
        logger.error(f"Error adding bulk pantry items: {e}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to add pantry items"
        )


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_pantry_item(
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete a specific pantry item.

    Args:
        item_id: ID of pantry item to delete
        current_user: Authenticated user
        db: Database session

    Returns:
        No content

    Raises:
        HTTPException: If item not found or deletion fails
    """
    try:
        item = db.query(UserPantry).filter(
            UserPantry.id == item_id,
            UserPantry.user_id == current_user.id
        ).first()

        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Pantry item not found"
            )

        db.delete(item)
        db.commit()

        logger.info(f"Deleted pantry item {item_id} for user {current_user.id}")

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting pantry item: {e}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete pantry item"
        )


@router.delete("", status_code=status.HTTP_204_NO_CONTENT)
def clear_pantry(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Clear all pantry items for current user.

    Args:
        current_user: Authenticated user
        db: Database session

    Returns:
        No content

    Raises:
        HTTPException: If deletion fails
    """
    try:
        db.query(UserPantry).filter(
            UserPantry.user_id == current_user.id
        ).delete()

        db.commit()

        logger.info(f"Cleared all pantry items for user {current_user.id}")

    except Exception as e:
        logger.error(f"Error clearing pantry: {e}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to clear pantry"
        )
