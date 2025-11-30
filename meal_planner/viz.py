
"""
Visualization helpers for experiment results.

Reads experiment_results.csv and produces simple plots:
  - Boxplot of calorie MAE by mode
  - Bar chart of pantry utilization by mode
"""

from __future__ import annotations

import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path


def plot_results(csv_path: str = "experiment_results.csv", out_dir: str = "figures"):
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"{csv_path} not found. Run experiments.py first.")

    df = pd.read_csv(path)
    Path(out_dir).mkdir(parents=True, exist_ok=True)

    # Boxplot of calorie MAE by mode
    plt.figure()
    df.boxplot(column="calorie_mae", by="mode")
    plt.title("Calorie MAE by Mode")
    plt.suptitle("")
    plt.ylabel("MAE (kcal)")
    plt.savefig(Path(out_dir) / "calorie_mae_by_mode.png", bbox_inches="tight")

    # Bar chart of pantry utilization by mode
    plt.figure()
    util = df.groupby("mode")["pantry_utilization"].mean()
    util.plot(kind="bar")
    plt.ylabel("Average Pantry Utilization")
    plt.title("Pantry Utilization by Mode")
    plt.savefig(Path(out_dir) / "pantry_utilization_by_mode.png", bbox_inches="tight")


if __name__ == "__main__":
    plot_results()
