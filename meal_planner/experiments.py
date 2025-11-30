
"""
Experiment runner for the meal planner.

Allows you to compare:
  - LLM-only (stub)
  - Greedy baseline
  - Hybrid MILP

Under different pantry strictness and days/meals settings.
"""

from __future__ import annotations

import itertools
import pandas as pd

from .data_utils import get_data
from .planners import build_meal_requests, greedy_planner, llm_only_planner
from .milp_model import solve_milp, MilpConfig
from .metrics import summarize_metrics


def run_basic_experiments(output_csv: str = "experiment_results.csv") -> pd.DataFrame:
    data = get_data()

    modes = ["llm_only", "greedy", "hybrid"]
    strict_options = [True, False]
    days_options = [1, 2]
    meals_options = [["breakfast", "lunch", "dinner"], ["breakfast"]]

    rows = []
    for mode, strict, days, meals in itertools.product(modes, strict_options, days_options, meals_options):
        meal_requests = build_meal_requests(data, days=days, meals=meals, user_ids=None)

        if mode == "llm_only":
            plan_result = llm_only_planner(data, meal_requests)
        elif mode == "greedy":
            plan_result = greedy_planner(data, meal_requests, strict_pantry=strict)
        else:
            cfg = MilpConfig(mode="strict" if strict else "soft", delta_calories=50.0)
            plan_result = solve_milp(data, meal_requests, cfg)

        metrics = summarize_metrics(mode, data, meal_requests, plan_result)
        row = {
            "mode": mode,
            "strict_pantry": strict,
            "days": days,
            "meals": ",".join(meals),
        }
        row.update(metrics)
        rows.append(row)

    df = pd.DataFrame(rows)
    df.to_csv(output_csv, index=False)
    return df


if __name__ == "__main__":
    df = run_basic_experiments()
    print(df)
