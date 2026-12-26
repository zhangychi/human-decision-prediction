"""Paired cold-start and partial-history evaluation. Run with Python 3.10+ and NumPy."""
from pathlib import Path
import csv
import hashlib
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/house-votes-84.data"
OUT = ROOT / "results"
SEED = 418
SHA = "c87c14110a5ba91d4a1e313ec7392824458152bf071fa5f5452340488337936e"


def load():
    raw = DATA.read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha256(raw).hexdigest() == SHA
    # The original party target is discarded. One row is one member.
    codes = {"n": 0, "y": 1, "?": np.nan}
    y = np.array([[codes[c] for c in row[1:]]
                  for row in csv.reader(raw.decode("ascii").splitlines())])
    assert y.shape == (435, 16)
    return y


def predict(train, target, history, answers):
    """Estimate P(yea) from the train fold. No access to the query's target."""
    assert target not in history and len(set(history)) == len(history)
    ref = train[np.isfinite(train[:, target])]
    if not len(history):
        return float(ref[:, target].mean())
    votes = ref[:, history]
    overlap = np.isfinite(votes).sum(axis=1)
    agree = (votes == answers).sum(axis=1)
    # Two pseudo-observations shrink sparse matches toward chance.
    similarity = (agree + 1) / (overlap + 2)
    return float(np.average(ref[:, target], weights=similarity ** 4))


def experiment(y):
    rng = np.random.default_rng(SEED)
    rows = []
    for f, test in enumerate(np.array_split(rng.permutation(len(y)), 5)):
        train_ids = np.setdiff1d(np.arange(len(y)), test)
        assert not np.intersect1d(train_ids, test).size
        train = y[train_ids]
        for i in test:
            known = np.flatnonzero(np.isfinite(y[i]))
            if len(known) < 9:
                continue
            for target in known:
                candidates = rng.permutation(known[known != target])
                for k in (0, 2, 4, 8):
                    history = candidates[:k]
                    p = predict(train, target, history, y[i, history])
                    rows.append((i, target, f, k, y[i, target], p))
    return np.array(rows)


def summarize(rows):
    members = np.unique(rows[:, 0])
    # Resample people, preserving paired predictions and within-person dependence.
    rng = np.random.default_rng(311)
    boot = rng.integers(len(members), size=(2000, len(members)))
    reference = rows[rows[:, 3] == 0]
    assert len(set(map(tuple, reference[:, :2]))) == len(reference)
    summary = []
    for k in (0, 2, 4, 8):
        subset = rows[rows[:, 3] == k]
        assert np.array_equal(subset[:, [0, 1, 2, 4]], reference[:, [0, 1, 2, 4]])
        correct = (subset[:, 5] >= .5) == subset[:, 4]
        loss = (subset[:, 5] - subset[:, 4]) ** 2
        stats = np.array([(correct[subset[:, 0] == i].mean(),
                           loss[subset[:, 0] == i].mean()) for i in members])
        if k == 0:
            baseline = stats[:, 0]
        delta = stats[:, 0] - baseline
        low, high = np.quantile(delta[boot].mean(axis=1), [.025, .975])
        summary.append([k, len(members), len(subset), *stats.mean(axis=0), delta.mean(), low, high])
    return summary


if __name__ == "__main__":
    rows = experiment(load())
    OUT.mkdir(exist_ok=True)
    with (OUT / "scores.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow("history,members,targets,accuracy,brier,delta,low,high".split(","))
        for row in summarize(rows):
            w.writerow(row[:3] + [round(v, 6) for v in row[3:]])
