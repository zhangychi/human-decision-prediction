"""Guard against target leakage and changes to the paired evaluation."""
import numpy as np
from benchmark import load, predict, experiment, summarize

y = load()
try:
    predict(y, 2, np.array([2]), np.array([0]))
except AssertionError:
    pass
else:
    raise ValueError("Target was allowed into history")
rows = experiment(y)
scores = summarize(rows)
assert len(rows) == 6558 * 4
assert np.all((rows[:, 5] >= 0) & (rows[:, 5] <= 1))
for member in np.unique(rows[:, 0]):
    assert len(set(rows[rows[:, 0] == member, 2])) == 1
assert all(s[1:3] == [431, 6558] for s in scores)
print("Paired targets, fold membership, probability range and leakage checks passed.")
