"""
SQLAlchemy database models for the cooking chatbot application.
Defines tables for users, profiles, pantries, and meal plans.
"""

from sqlalchemy import Boolean, Column, Integer, String, Float, Text, ForeignKey, DateTime, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()


class User(Base):
    """User model for authentication and user management."""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    profile = relationship("UserProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    pantry_items = relationship("UserPantry", back_populates="user", cascade="all, delete-orphan")
    meal_plans = relationship("MealPlan", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User(id={self.id}, email='{self.email}', active={self.is_active})>"


class UserProfile(Base):
    """User dietary profile and preferences."""

    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)

    # Biometric data
    age = Column(Integer, nullable=True)
    sex = Column(String(10), nullable=True)
    height_cm = Column(Float, nullable=True)
    weight_kg = Column(Float, nullable=True)

    # Activity and goals
    activity_level = Column(String(50), nullable=True)  # low, moderate, high
    goal = Column(String(50), nullable=True)  # lose, maintain, gain
    diet_type = Column(String(50), nullable=True)  # omnivore, vegetarian, vegan

    # Calorie targets per meal
    breakfast_calories = Column(Float, nullable=True)
    lunch_calories = Column(Float, nullable=True)
    dinner_calories = Column(Float, nullable=True)

    # Macro targets
    protein_target_g = Column(Float, nullable=True)
    carb_target_g = Column(Float, nullable=True)
    fat_target_g = Column(Float, nullable=True)

    # Restrictions and preferences
    allergies = Column(Text, nullable=True)  # Comma-separated list
    excluded_ingredients = Column(Text, nullable=True)  # Comma-separated list
    cuisine_preferences = Column(Text, nullable=True)  # Comma-separated list

    # Constraints
    max_prep_time_min = Column(Integer, nullable=True)
    budget_per_week_usd = Column(Float, nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", back_populates="profile")

    def __repr__(self):
        return f"<UserProfile(user_id={self.user_id}, diet={self.diet_type})>"


class UserPantry(Base):
    """User pantry inventory items."""

    __tablename__ = "user_pantries"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Ingredient details
    ingredient = Column(String(255), nullable=False)
    quantity = Column(Float, nullable=False)
    unit = Column(String(50), nullable=False)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", back_populates="pantry_items")

    def __repr__(self):
        return f"<UserPantry(user_id={self.user_id}, ingredient='{self.ingredient}', qty={self.quantity} {self.unit})>"


class MealPlan(Base):
    """Meal plan history and results."""

    __tablename__ = "meal_plans"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Plan configuration
    mode = Column(String(50), nullable=False)  # llm_only, greedy, hybrid
    days = Column(Integer, default=1, nullable=False)

    # Plan data (stored as JSON)
    plan_data = Column(JSON, nullable=False)  # Full plan with assignments

    # Metrics
    calorie_mae = Column(Float, nullable=True)
    pantry_utilization = Column(Float, nullable=True)
    portion_realism = Column(Float, nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", back_populates="meal_plans")

    def __repr__(self):
        return f"<MealPlan(id={self.id}, user_id={self.user_id}, mode='{self.mode}', days={self.days})>"
