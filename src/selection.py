"""Recompute both validation choices before opening the held-out scores."""
import csv
from collections import defaultdict
from math import isfinite
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "llm-experiments"
DIRECTION = {"accuracy": 1, "mae": -1, "allocation_mae": -1, "edit_similarity": 1}


def load(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def score(text, metric):
    value = float(text)
    require(isfinite(value) and value >= 0, "Invalid score")
    require(DIRECTION[metric] < 0 or value <= 1, "Proportion exceeds one")
    return value


def select(scores, metric):
    """The smallest round or model ID breaks ties. No test scores are accepted."""
    direction = DIRECTION[metric]
    return min(scores, key=lambda i: (-direction * scores[i], i))


def validate(records):
    sizes = {"candidate": 5, "baseline": 25}
    values = defaultdict(dict)
    metrics = {}
    for r in records:
        task, metric, family = r["task"], r["metric"], r["family"]
        require(family in sizes and metric in DIRECTION, "Unknown family or metric")
        require(metrics.setdefault(task, metric) == metric, "Inconsistent task metric")
        index = int(r["index"])
        group = values[task, family]
        require(index not in group, "Duplicate validation entry")
        group[index] = score(r["score"], metric)
    choices = {}
    for task, metric in metrics.items():
        for family, size in sizes.items():
            group = values[task, family]
            require(set(group) == set(range(1, size + 1)), f"Incomplete {task}: {family}")
            choices[task, family] = select(group, metric)
    return metrics, values, choices


def evaluate():
    metrics, values, choices = validate(load(DATA / "validation.csv"))
    tests = load(DATA / "pilot.csv")
    names = [r["model"] for r in load(ROOT / "benchmark" / "summary.csv")]
    require(len(tests) == len(metrics) == 5 and {r["task"] for r in tests} == set(metrics),
            "Pilot tasks do not match validation tasks")
    for r in tests:
        task, metric = r["task"], r["metric"]
        idx = choices[task, "baseline"]
        require(metric == metrics[task], "Different test metric")
        require(int(r["selected_round"]) == choices[task, "candidate"], "Wrong round")
        require(idx == int(r["baseline_id"]) and names[idx - 1] == r["baseline"],
                "Wrong baseline")
        lhs = score(r["candidate_test"], metric)
        rhs = score(r["baseline_test"], metric)
        r["advantage"] = DIRECTION[metric] * (lhs - rhs)
    return tests, values, choices


def design():
    rows = load(DATA / "design.csv")
    fields = ["datasets", "train_rows", "validation_rows", "planned_test_rows",
              "datasets_with_user_columns", "baseline_checks"]
    cells = {}
    for r in rows:
        key = r["task"], r["split"]
        require(key not in cells, "Duplicate design cell")
        counts = [int(r[k]) for k in fields]
        require(min(counts) >= 0 and counts[0] >= counts[4] and counts[0]*25 == counts[5],
                "Inconsistent design counts")
        cells[key] = counts[0]
    require([sum(int(r[k]) for r in rows) for k in fields] ==
            [100, 75242, 27192, 27158, 37, 2500], "Unexpected cohort totals")
    return cells


def summary():
    cells = design()
    tests, _, _ = evaluate()
    require(sum(int(r["test_rows"]) for r in tests) == 2427, "Pilot count changed")
    print(f"Expansion | {sum(cells.values())} datasets, design only")
    print("Pilot | advantage over validation-selected baseline in native units")
    for r in tests:
        print(f"{r['task']:<23} R{r['selected_round']}  {r['metric']:<16} "
              f"{r['advantage']:+.6g}  vs {r['baseline']}")


if __name__ == "__main__":
    summary()
