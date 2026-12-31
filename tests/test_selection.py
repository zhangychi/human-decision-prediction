"""Check the aggregate release. Run from the repository root with unittest."""
import unittest

from src.selection import DATA, DIRECTION, design, evaluate, load, select, validate


class SelectionTests(unittest.TestCase):
    def test_metric_direction_and_ties(self):
        values = {3: 0.8, 2: 0.8, 1: 0.3}
        self.assertEqual(select(values, "accuracy"), 2)
        self.assertEqual(select(values, "edit_similarity"), 2)
        self.assertEqual(select(values, "mae"), 1)
        self.assertEqual(select(values, "allocation_mae"), 1)

    def test_validation_rejects_bad_inputs(self):
        records = load(DATA / "validation.csv")
        for case in [records[1:], records + records[:1],
                     [dict(records[0], score="nan")] + records[1:]]:
            with self.assertRaises(ValueError):
                validate(case)

    def test_pilot(self):
        tests, _, chosen = evaluate()
        self.assertEqual(sum(int(t["test_rows"]) for t in tests), 2427)
        self.assertEqual([t["task"] for t in tests if t["advantage"] > 0],
                         ["Donation allocation"])
        self.assertEqual(chosen["Anagram response", "candidate"], 3)

    def test_followup_matches_locked_choices(self):
        tests, _, chosen = evaluate()
        follow = load(DATA / "followup.csv")
        by_task = {r["task"]: r for r in follow}
        self.assertEqual(len(follow), 5)
        changes = []
        for row in tests:
            task, metric = row["task"], row["metric"]
            n = chosen[task, "candidate"]
            same = by_task[task]
            self.assertEqual(metric, same["metric"])
            score = float(same[f"test_round_{n}"])
            self.assertEqual(score, float(row["candidate_test"]))
            changes.append(DIRECTION[metric] * (score - float(same["test_round_1"])))
        self.assertEqual(sum(x > 0 for x in changes), 2)
        self.assertEqual(changes.count(0), 2)

    def test_expansion(self):
        cells = design()
        counts = lambda label, i: sum(n for key, n in cells.items() if key[i] == label)
        self.assertEqual([counts(label, 0) for label in
                          ["Binary choice", "Numerical regression", "Allocation", "Anagram response"]],
                         [54, 37, 6, 3])
        self.assertEqual([counts(label, 1) for label in
                          ["single_between", "multi_between", "multi_within"]], [58, 27, 15])


if __name__ == "__main__":
    unittest.main()
