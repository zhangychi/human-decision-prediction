"""Verify that evaluation populations and summaries agree between pipelines."""
from compare import encode, OUT, load, NAMES
import numpy as np
import csv


def read(name):
    with (OUT / (name + ".csv")).open() as f:
        return list(csv.DictReader(f))


y = load()
i = np.argmax(np.isfinite(y).sum(axis=1))
before = encode(y, i, 0, np.arange(1, 9))
y[i, 0] = 1-y[i, 0]
assert np.array_equal(before, encode(y, i, 0, np.arange(1, 9)))
scores = read("scores")
models = read("models")
for index in (0, 1):
    for metric in ("brier", "accuracy"):
        assert scores[-index][metric] == models[index][metric]
for name in NAMES:
    for file, key in [("folds", "targets"), ("issues", "n"), ("calibration", "n")]:
        rows = [r for r in read(file) if r["model"] == name]
        assert sum(int(r[key]) for r in rows) == 6558
    assert sum(int(r["members"]) for r in read("folds") if r["model"] == name) == 431
print("Target masking and all aggregate counts verified.")
