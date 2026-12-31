"""Inspect saved results or rerun the independent UCI experiment."""
import argparse
import csv
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def rows(path):
    with (ROOT / path).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def summarize():
    """Read the checked-in tables without altering any files."""
    from src.selection import summary
    summary()
    models = rows("benchmark/summary.csv")
    print(f"Collaboration | {len(models)} model families, rounded summaries")
    for field, label in (("accuracy_pct", "Accuracy"),
                         ("mae_gain_pct", "MAE reduction"),
                         ("edit_similarity_pct", "Edit similarity")):
        best = max(float(r[field]) for r in models)
        leaders = [r["model"] for r in models if float(r[field]) == best]
        print(f"{label}: {best:.2f}% ({', '.join(leaders)})")
    print("Selected models | Median MAE reduction by task")
    for r in rows("benchmark/selected.csv"):
        print(f"{r['model']:<24} regression {float(r['regression_gain_pct']):+6.2f}%  "
              f"allocation {float(r['allocation_gain_pct']):+6.2f}%")
    print("Independent UCI experiment | Member-weighted accuracy")
    for r in rows("results/scores.csv"):
        print(f"{r['history']} votes shown: {float(r['accuracy']):.1%}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summary", action="store_true",
                        help="Read saved CSV files using the Python standard library.")
    if parser.parse_args().summary:
        summarize()
        return
    env = dict(os.environ, OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", OMP_NUM_THREADS="1")
    for script in ['benchmark', 'compare', 'plot', 'check', 'audit']:
        print("Running", script, flush=True)
        subprocess.run([sys.executable, str(ROOT / "src" / (script + ".py"))],
                       check=True, env=env)


if __name__ == "__main__":
    main()
