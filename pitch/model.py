"""Business case. Every input is an estimate from model.csv."""
import csv
from pathlib import Path


def inputs():
    with (Path(__file__).parent / "model.csv").open() as f:
        return {r["input"]: float(r["value"]) for r in csv.DictReader(f)}


def case(escalated, i=None):
    i = i or inputs()
    n = i["monthly_calls"] * i["eligible_share"]
    if n <= 0:
        return None
    cost = i["minutes"] * i["ai_rate"] + escalated * i["human_cost"] + i["fixed"] / n
    saving = round(n * (i["human_cost"] - cost), 2)
    return {"calls": n, "human_spend": n * i["human_cost"], "cost": round(cost, 2),
            "saving": saving, "payback": round(i["setup"] / saving, 1) if saving > 0 else None}
