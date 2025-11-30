
"""
Data loading and normalization utilities for the pantry-only multi-user meal planner.

This module corresponds to the "data layer" in the project proposal:
- Load recipe, pantry, profile, synonyms, and unit conversion tables.
- Canonicalize ingredient names using synonyms.
- Convert quantities to base units using unit conversions.
- Build a long recipe×ingredient table for optimization and analysis.
"""

from __future__ import annotations

import math
from functools import lru_cache
from typing import Dict, Tuple, List, Optional

import numpy as np
import pandas as pd
from pathlib import Path
from sqlalchemy.orm import Session


DATA_DIR = Path(__file__).resolve().parent / "data"


def _safe_list_split(s: str) -> List[str]:
    if s is None or (isinstance(s, float) and math.isnan(s)):
        return []
    parts = [p.strip() for p in str(s).replace(",", ";").split(";")]
    return [p for p in parts if p]


def load_recipes(path: str | Path | None = None) -> pd.DataFrame:
    """
    Load recipes from an Excel file.
    Expected columns (can be adapted to the real dataset):
      - recipe_id
      - recipe_name
      - ingredients        (semi-colon separated)
      - ingredient_amounts (semi-colon separated)
      - ingredient_units   (semi-colon separated)
      - calories
      - meal_type
    """
    if path is None:
        path = DATA_DIR / "recipes_example.xlsx"
    df = pd.read_excel(path)
    return df


def load_pantry(path: str | Path | None = None) -> pd.DataFrame:
    """
    Load pantry stock.
    Expected columns:
      - ingredient
      - quantity
      - unit
    """
    if path is None:
        path = DATA_DIR / "pantry_example.csv"
    df = pd.read_csv(path)
    return df


def load_profiles(path: str | Path | None = None) -> pd.DataFrame:
    """
    Load user profiles with per-meal calorie targets.
    Expected columns (example):
      - user_id
      - name
      - breakfast_calories
      - lunch_calories
      - dinner_calories
    """
    if path is None:
        path = DATA_DIR / "profiles_example.csv"
    df = pd.read_csv(path)
    return df


def load_synonyms(path: str | Path | None = None) -> pd.DataFrame:
    """
    Load ingredient synonym mapping.
    Expected columns:
      - raw
      - canonical
    """
    if path is None:
        path = DATA_DIR / "synonyms_example.csv"
    df = pd.read_csv(path)
    return df


def load_unit_conversions(path: str | Path | None = None) -> pd.DataFrame:
    """
    Load unit conversion mapping.
    Expected columns:
      - from_unit
      - to_unit
      - factor
    """
    if path is None:
        path = DATA_DIR / "unit_conversions_example.csv"
    df = pd.read_csv(path)
    return df


def load_user_pantry_from_db(user_id: int, db: Session) -> pd.DataFrame:
    """
    Load user's pantry from database.

    Args:
        user_id: User ID
        db: Database session

    Returns:
        DataFrame with columns: ingredient, quantity, unit
    """
    from db.models import UserPantry

    pantry_items = db.query(UserPantry).filter(UserPantry.user_id == user_id).all()

    if not pantry_items:
        # Return empty DataFrame with correct columns
        return pd.DataFrame(columns=['ingredient', 'quantity', 'unit'])

    rows = [
        {
            'ingredient': item.ingredient,
            'quantity': item.quantity,
            'unit': item.unit
        }
        for item in pantry_items
    ]

    return pd.DataFrame(rows)


def load_user_profile_from_db(user_id: int, db: Session) -> pd.DataFrame:
    """
    Load user's profile from database.

    Args:
        user_id: User ID
        db: Database session

    Returns:
        DataFrame with profile data (single row).
        Uses sensible defaults if user hasn't set custom values.
    """
    from db.models import UserProfile

    profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()

    # Format user_id as string for consistency with planner expectations
    formatted_user_id = f"user_{user_id}"

    if not profile:
        # Return defaults if no profile exists
        return pd.DataFrame([{
            'user_id': formatted_user_id,
            'breakfast_calories': 400,
            'lunch_calories': 600,
            'dinner_calories': 700
        }])

    return pd.DataFrame([{
        'user_id': formatted_user_id,
        'breakfast_calories': profile.breakfast_calories or 400,
        'lunch_calories': profile.lunch_calories or 600,
        'dinner_calories': profile.dinner_calories or 700
    }])


def build_synonym_dict(df: pd.DataFrame) -> Dict[str, str]:
    """
    Build a dictionary mapping lowercased raw ingredient name -> canonical name.
    """
    mapping = {}
    for _, row in df.iterrows():
        raw = str(row["raw"]).strip().lower()
        can = str(row["canonical"]).strip().lower()
        if raw:
            mapping[raw] = can
    return mapping


def canonicalize_name(name: str, synonyms: Dict[str, str]) -> str:
    n = str(name).strip().lower()
    return synonyms.get(n, n)


def build_unit_dict(df: pd.DataFrame) -> Dict[Tuple[str, str], float]:
    """
    Build a dictionary mapping (from_unit, to_unit) -> factor.
    """
    mapping: Dict[Tuple[str, str], float] = {}
    for _, row in df.iterrows():
        fu = str(row["from_unit"]).strip().lower()
        tu = str(row["to_unit"]).strip().lower()
        factor = float(row["factor"])
        mapping[(fu, tu)] = factor
    return mapping


def convert_quantity(qty: float, from_unit: str, to_unit: str, unit_map: Dict[Tuple[str, str], float]) -> Tuple[float, str]:
    fu = str(from_unit).strip().lower()
    tu = str(to_unit).strip().lower()
    if fu == tu:
        return float(qty), tu
    factor = unit_map.get((fu, tu))
    if factor is None:
        # If no conversion known, keep as-is
        return float(qty), fu
    return float(qty) * factor, tu


def build_recipe_ingredient_table(
    recipes: pd.DataFrame,
    synonyms_df: pd.DataFrame | None = None,
    units_df: pd.DataFrame | None = None,
    target_unit: str = "g",
) -> pd.DataFrame:
    """
    Build a long-form (recipe_id, ingredient, qty, unit, meal_type, calories) table.
    Applies synonym and unit conversions as configured.
    """
    syn_map = build_synonym_dict(synonyms_df) if synonyms_df is not None else {}
    unit_map = build_unit_dict(units_df) if units_df is not None else {}

    rows = []
    for _, r in recipes.iterrows():
        ing_list = _safe_list_split(r.get("ingredients", ""))
        amt_list = _safe_list_split(r.get("ingredient_amounts", ""))
        unit_list = _safe_list_split(r.get("ingredient_units", ""))

        # Align lengths by padding with None
        n = max(len(ing_list), len(amt_list), len(unit_list))
        ing_list += [""] * (n - len(ing_list))
        amt_list += [""] * (n - len(amt_list))
        unit_list += [""] * (n - len(unit_list))

        for ing, amt, unit in zip(ing_list, amt_list, unit_list):
            if not ing:
                continue
            try:
                qty = float(amt) if amt not in ("", None) else 0.0
            except ValueError:
                qty = 0.0

            can_ing = canonicalize_name(ing, syn_map)
            qty_conv, unit_conv = convert_quantity(qty, unit or target_unit, target_unit, unit_map)

            rows.append({
                "recipe_id": r["recipe_id"],
                "recipe_name": r.get("recipe_name"),
                "ingredient": can_ing,
                "qty": qty_conv,
                "unit": unit_conv,
                "meal_type": r.get("meal_type"),
                "calories": r.get("calories"),
            })

    long_df = pd.DataFrame(rows)
    return long_df


class PlannerData:
    """
    Container object for all loaded and normalized data.
    Supports loading user-specific pantry and profile from database.
    """

    def __init__(self, user_id: Optional[int] = None, db: Optional[Session] = None):
        self.recipes_raw = load_recipes()
        self.synonyms = load_synonyms()
        self.unit_conversions = load_unit_conversions()

        self.recipes_long = build_recipe_ingredient_table(
            self.recipes_raw,
            self.synonyms,
            self.unit_conversions,
            target_unit="g",
        )

        # Load user-specific or default pantry and profile
        if user_id and db:
            self.pantry_raw = load_user_pantry_from_db(user_id, db)
            self.profiles_raw = load_user_profile_from_db(user_id, db)
        else:
            self.pantry_raw = load_pantry()
            self.profiles_raw = load_profiles()

        # Canonicalize pantry ingredients
        syn_map = build_synonym_dict(self.synonyms)
        self.pantry = self.pantry_raw.copy()
        self.pantry["ingredient"] = self.pantry["ingredient"].apply(lambda x: canonicalize_name(x, syn_map))
        # Convert pantry units to g where applicable
        unit_map = build_unit_dict(self.unit_conversions)
        converted_qty = []
        converted_unit = []
        for _, row in self.pantry.iterrows():
            q, u = convert_quantity(row["quantity"], row["unit"], "g", unit_map)
            converted_qty.append(q)
            converted_unit.append(u)
        self.pantry["qty"] = converted_qty
        self.pantry["unit"] = converted_unit

    def to_dict(self):
        return {
            "recipes_raw": self.recipes_raw,
            "pantry": self.pantry,
            "profiles": self.profiles_raw,
            "recipes_long": self.recipes_long,
        }


@lru_cache(maxsize=1)
def get_data(user_id: Optional[int] = None, db: Optional[Session] = None) -> PlannerData:
    """
    Accessor for PlannerData. Can load user-specific data or defaults.

    Args:
        user_id: Optional user ID for user-specific data
        db: Optional database session

    Returns:
        PlannerData instance (cached if no user_id)
    """
    # Note: Caching only works for default case (no user_id)
    # For user-specific data, each call creates a new instance
    if user_id and db:
        return PlannerData(user_id=user_id, db=db)
    else:
        # Use cached default data
        return _get_default_data()


@lru_cache(maxsize=1)
def _get_default_data() -> PlannerData:
    """Cached default data accessor."""
    return PlannerData()
