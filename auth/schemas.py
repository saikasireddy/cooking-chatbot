"""
Pydantic schemas for authentication and user management.
Used for request/response validation in FastAPI endpoints.
"""

from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime


class UserBase(BaseModel):
    """Base user schema with common fields."""
    email: EmailStr
    full_name: Optional[str] = None


class UserCreate(UserBase):
    """Schema for user registration."""
    password: str = Field(..., min_length=8, description="Password must be at least 8 characters")


class UserLogin(BaseModel):
    """Schema for user login."""
    email: EmailStr
    password: str


class UserResponse(UserBase):
    """Schema for user response (excludes password)."""
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True  # Allows ORM model to dict conversion


class Token(BaseModel):
    """Schema for JWT token response."""
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Schema for data stored in JWT token."""
    email: Optional[str] = None


class UserProfileCreate(BaseModel):
    """Schema for creating/updating user profile."""
    age: Optional[int] = Field(None, ge=0, le=150)
    sex: Optional[str] = Field(None, pattern="^(M|F|Other)$")
    height_cm: Optional[float] = Field(None, gt=0, le=300)
    weight_kg: Optional[float] = Field(None, gt=0, le=500)
    activity_level: Optional[str] = Field(None, pattern="^(low|moderate|high)$")
    goal: Optional[str] = Field(None, pattern="^(lose|maintain|gain)$")
    diet_type: Optional[str] = Field(None, pattern="^(omnivore|vegetarian|vegan|pescatarian)$")
    breakfast_calories: Optional[float] = Field(None, ge=0, le=3000)
    lunch_calories: Optional[float] = Field(None, ge=0, le=3000)
    dinner_calories: Optional[float] = Field(None, ge=0, le=3000)
    protein_target_g: Optional[float] = Field(None, ge=0)
    carb_target_g: Optional[float] = Field(None, ge=0)
    fat_target_g: Optional[float] = Field(None, ge=0)
    allergies: Optional[str] = None
    excluded_ingredients: Optional[str] = None
    cuisine_preferences: Optional[str] = None
    max_prep_time_min: Optional[int] = Field(None, ge=0, le=300)
    budget_per_week_usd: Optional[float] = Field(None, ge=0)


class UserProfileResponse(UserProfileCreate):
    """Schema for user profile response."""
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class PantryItemCreate(BaseModel):
    """Schema for creating/updating pantry item."""
    ingredient: str = Field(..., min_length=1, max_length=255)
    quantity: float = Field(..., gt=0)
    unit: str = Field(..., min_length=1, max_length=50)


class PantryItemResponse(PantryItemCreate):
    """Schema for pantry item response."""
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
