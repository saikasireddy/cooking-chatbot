
"""
Simple natural-language intent parser for the meal planner.

This is a lightweight, LLM-free approximation of the "LLM front-end" described
in the proposal. It parses chat_text into:
- Number of days
- Meals (breakfast, lunch, dinner)
- Strict vs soft pantry
- Planning mode (llm_only, greedy, hybrid)

A real system would call an LLM; this module is intentionally deterministic
so that the project remains runnable without external APIs.
"""

from __future__ import annotations

import re
from typing import Dict, List, Tuple

from .data_utils import PlannerData
from .planners import build_meal_requests


DEFAULT_MEALS = ["breakfast", "lunch", "dinner"]


def simple_intent_parser(chat_text: str, data: PlannerData) -> Tuple[Dict, str]:
    """
    Parse a natural-language chat string into a parameter dict for planning.
    Returns (params_dict, explanation_string).

    Supported phrases (best-effort):
      - "for X days"
      - explicit meals: "breakfast", "lunch", "dinner"
      - "soft pantry" / "strict pantry"
      - "use greedy", "use milp", "use hybrid"
    """
    text = chat_text.lower()

    # Days
    m = re.search(r"for\s+(\d+)\s+day", text)
    days = int(m.group(1)) if m else 1

    # Meals
    meals = [m for m in DEFAULT_MEALS if m in text]
    if not meals:
        meals = DEFAULT_MEALS

    # Pantry mode
    strict_pantry = True
    if "soft pantry" in text or "relax pantry" in text:
        strict_pantry = False

    # Mode
    mode = "hybrid"
    if "greedy" in text:
        mode = "greedy"
    elif "llm only" in text or "llm-only" in text:
        mode = "llm_only"
    elif "milp" in text or "optimizer" in text:
        mode = "hybrid"

    # Build meal requests using all profiles
    meal_requests = build_meal_requests(data, days=days, meals=meals, user_ids=None)

    explanation = (
        f"Parsed intent as: days={days}, meals={meals}, "
        f"strict_pantry={strict_pantry}, mode={mode}, "
        f"num_requests={len(meal_requests)}."
    )

    params = {
        "days": days,
        "meals": meals,
        "strict_pantry": strict_pantry,
        "mode": mode,
        "meal_requests": meal_requests,
    }
    return params, explanation
