# Predicting human decisions with LLM-designed models

[100-dataset design](llm-experiments/README.md) · [Pilot data](llm-experiments/pilot.csv) · [25 baselines](benchmark/README.md) · [Runnable example](examples/voting_prediction/README.md)

**Can an LLM use validation feedback to design a better predictor of human choices?** I give the LLM a task description, a feature schema and training summaries. It writes a fitting function. A local program trains the proposed model, evaluates it and returns validation feedback for the next round. The fitted model makes the individual predictions.

## A study across 100 datasets

The next experiment covers **100 additional datasets** drawn from a larger behavioral benchmark. In 85, the model predicts decisions by people absent from training (*between*). In 15, it predicts held-out decisions by returning participants (*within*). Single and multiple refer to the number of items in the task.

![Planned sample of 54 binary choice, 37 numerical regression, 6 allocation and 3 anagram datasets, grouped by split](llm-experiments/design.svg)

**Status · 30 December 2026.** All 100 datasets passed input and baseline validation checks. Eight finished five rounds of candidate validation and a ninth finished two rounds. No held-out results are available for this expansion.

The sampling plan fixes one split per dataset. It excludes the five pilot tasks below. [Cohort counts and eligibility](llm-experiments/README.md) · [Download the aggregate design](llm-experiments/design.csv)

## What happened in the five-task pilot?

For each task, validation selected one of five LLM-designed candidates and one of 25 fixed baselines. The table compares those two models on the same held-out responses. **The LLM-designed model led on donation allocation**, reducing mean absolute error by 2.47% relative to the selected FT-Transformer. The baseline led on the other four tasks.

| Task | Test rows | Metric | LLM-designed | Selected baseline | Baseline model |
| --- | ---: | --- | ---: | ---: | --- |
| Intertemporal choice | 603 | Accuracy ↑ | 61.86% | **65.17%** | Tabular ResNet |
| Information sharing | 1,232 | Accuracy ↑ | 68.02% | **68.26%** | Spline GAM |
| Donation allocation | 432 | MAE ↓ | **20.40** | 20.92 | FT-Transformer |
| Numerical estimation | 95 | MAE ↓ | 275,703 | **272,679** | K-means prototype |
| Anagram response | 65 | Edit similarity ↑ | 0.5810 | **0.6087** | MiniLM + head |

These are exploratory comparisons on 2,427 responses. The search budgets differ, and the tasks use different outcome scales. Information sharing required a separate rerun after a formatting failure. [Protocol, rerun and limitations](llm-experiments/README.md#pilot-protocol)

### Did better validation scores carry over?

On intertemporal choice, validation accuracy increased in all five rounds, from **70.32% to 75.12%**. A [follow-up check of frozen models](llm-experiments/README.md#follow-up-on-frozen-models) showed that test accuracy also rose, from **57.38% to 61.86%**. The final model still trailed the baseline by 3.32 percentage points. On information sharing, the first and selected rounds had identical test accuracy.

![Validation scores for five rounds of each task with the selected round marked](llm-experiments/validation.svg)

[150 validation scores](llm-experiments/validation.csv) · [Selection code](src/selection.py) · [Held-out scores](llm-experiments/pilot.csv)

## Does a participant’s history matter?

In the larger [25-model benchmark](benchmark/README.md), 135 regression datasets supported both splits. XGBoost’s median reduction in error relative to a constant was **8.17% for new participants** and **16.55% for returning participants** on these same datasets. The held-out decisions also change between splits, so the gap cannot be attributed to personal history alone.

In a [separate UCI voting experiment](examples/voting_prediction/README.md), I kept 6,558 target votes fixed and varied the history available for each member. Revealing two other votes raised mean member accuracy from 56.4% to 75.6%. The example includes the public data, model code and leakage checks.

## Reproduce the comparisons

From the repository root, use Python 3.11+ with the standard library:

```bash
python run.py --summary
python -m unittest discover -s tests
python src/figures.py
```

The first command reselects the pilot models from validation scores and checks them against the saved test table. The last command regenerates the two figures above. [Run the independent voting experiment](examples/voting_prediction/README.md) to train models locally.

**Research scope.** This ongoing collaboration shares aggregate results and evaluation code. Participant records, prompts, generated fitting functions and the training infrastructure remain private.
