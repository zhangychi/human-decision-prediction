"""Five estimators on the same members, masked votes and eight-vote histories."""
import csv
import numpy as np
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import BernoulliNB
from benchmark import load, predict, SEED, OUT

NAMES = ["Issue rate", "Similarity", "Naive Bayes", "Logistic", "Extra Trees"]


def write(name, fields, rows):
    with (OUT / name).open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(fields.split())
        for row in rows:
            writer.writerow([round(float(x), 6) if isinstance(x, (float, np.floating))
                             else x for x in row])


def encode(y, i, issue, history):
    # Two bits per issue distinguish no, yes and unobserved. Always drop target bits.
    assert issue not in history and len(set(history)) == 8
    values = y[i, history]
    assert np.isfinite(values).all()
    row = np.zeros((16, 2))
    row[history, values.astype(int)] = 1
    return np.delete(row, issue, axis=0).ravel()


def train_rows(y, ids, issue, seed):
    rng = np.random.default_rng(seed)
    features, labels = [], []
    for i in ids:
        if not np.isfinite(y[i, issue]):
            continue
        known = np.flatnonzero(np.isfinite(y[i]))
        if len(known) < 9:
            continue
        history = rng.permutation(known[known != issue])[:8]
        features.append(encode(y, i, issue, history))
        labels.append(y[i, issue])
    return np.array(features), np.array(labels)


def predict_all(y):
    rng = np.random.default_rng(SEED)
    output = []
    for fold, test in enumerate(np.array_split(rng.permutation(len(y)), 5)):
        train = np.setdiff1d(np.arange(len(y)), test)
        assert not set(train).intersection(test)
        pool = y[train]
        queries = [[] for _ in range(16)]
        for i in test:
            known = np.flatnonzero(np.isfinite(y[i]))
            if len(known) >= 9:
                for issue in known:
                    h = rng.permutation(known[known != issue])[:8]
                    queries[issue].append((i, h))
        for issue, cases in enumerate(queries):
            seed = 700 + 16 * fold + issue
            X, target = train_rows(y, train, issue, seed)
            query = np.array([encode(y, i, issue, h) for i, h in cases])
            models = [BernoulliNB(alpha=1.0), LogisticRegression(C=1, max_iter=500),
                      ExtraTreesClassifier(n_estimators=100, min_samples_leaf=3,
                                           max_features="sqrt", random_state=seed)]
            probs = np.column_stack([m.fit(X, target).predict_proba(query)[:, 1]
                                     for m in models])
            rate = np.nanmean(pool[:, issue])
            for (i, h), p in zip(cases, probs):
                sim = predict(pool, issue, h, y[i, h])
                output.append([i, issue, fold, y[i, issue], rate, sim, *p])
    return np.array(output)


def report(rows):
    member, issue, fold, truth = rows[:, :4].T
    prob = rows[:, 4:]
    assert len(set(zip(member, issue))) == len(rows) == 6558
    assert ((prob >= 0) & (prob <= 1)).all()
    hits = (prob >= .5) == truth[:, None]
    squared = (prob - truth[:, None]) ** 2
    members = np.unique(member)
    assert len(members) == 431
    def means(matrix):
        return np.array([matrix[member == i].mean(axis=0) for i in members])
    acc, brier = means(hits), means(squared)
    boot = np.random.default_rng(311).integers(len(members), size=(2000, len(members)))
    table = []
    for j, name in enumerate(NAMES):
        delta = acc[:, j] - acc[:, 1]
        lo, hi = np.quantile(delta[boot].mean(axis=1), [.025, .975])
        table.append([name, acc[:, j].mean(), brier[:, j].mean(), delta.mean(), lo, hi])
    write("models.csv", "model accuracy brier delta_vs_similarity low high", table)
    write("folds.csv", "fold model members targets accuracy brier",
          ((f+1, name, len(np.unique(member[fold == f])), int(sum(fold == f)),
            hits[fold == f, j].mean(), squared[fold == f, j].mean())
           for f in range(5) for j, name in enumerate(NAMES)))
    by_issue = []
    calibration = []
    for j, name in enumerate(NAMES):
        for k in range(16):
            mask = issue == k
            by_issue.append([k+1, name, int(mask.sum()), truth[mask].mean(),
                             hits[mask, j].mean(), squared[mask, j].mean()])
        bins = np.minimum((prob[:, j] * 10).astype(int), 9)
        for k in range(10):
            mask = bins == k
            if mask.any():
                calibration.append([name, k, int(mask.sum()), prob[mask, j].mean(),
                                    truth[mask].mean()])
    write("issues.csv", "issue model n yes_rate accuracy brier", by_issue)
    write("calibration.csv", "model bin n predicted observed", calibration)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    report(predict_all(load()))
