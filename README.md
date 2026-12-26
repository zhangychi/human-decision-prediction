# Predicting human decisions across tasks and people

*Ongoing collaboration · Preliminary aggregate results*

[25-model comparison](benchmark/README.md) · [Summary data](benchmark/summary.csv) · [Independent UCI experiment](docs/methods.md)

**When does a model that predicts human choices well overall become a poor choice for a particular task?**

I checked participant identifiers and response coding, then evaluated 25 baselines in Python on fixed train–test splits. I distinguished predictions for people absent from training from predictions of new choices by people the model had seen before.

## XGBoost gained on regression and lost on allocation tasks

The main analysis covers **1,071 datasets and 1,261 test splits**. For numerical responses, I compared each model’s mean absolute error (MAE) with that of a constant predictor fitted on the training set.

XGBoost reduced MAE by a median of **3.01%** across 537 eligible splits. On regression tasks, the median reduction was **6.05%**. On tasks where people divided a fixed budget, the model **increased error by 15.87%**.

![XGBoost gains on regression and loses on allocation tasks. Huber improves on the constant in both task families by median MAE reduction.](benchmark/breakdown.svg)

Even the choice of summary matters. Linear SVR had the largest median improvement (3.27%). Huber improved on the constant more often, winning on 380 splits compared with 329 for linear SVR.

**Open question.** Does this reversal persist when we evaluate only people absent from training? Answering that requires a breakdown by both task and participant split. The [available summaries](benchmark/README.md) separate tasks only.

## How much does a person’s history help?

In a **separate experiment using public voting records**, I kept the same 6,558 target votes from 431 U.S. House members and varied how many of each member’s other votes the model could see. I excluded party affiliation.

| Other votes revealed | Mean accuracy per member | Gain over no history |
| ---: | ---: | ---: |
| 0 | 56.4% | — |
| 2 | 75.6% | +19.2 points |
| 4 | 78.1% | +21.7 points |
| 8 | 79.3% | +22.9 points |

The first two votes accounted for most of the gain. This measures how well other votes help reconstruct a hidden choice on the same set of issues. Forecasting a future vote would require a time-ordered evaluation.

[Five-model comparison and uncertainty](docs/methods.md) · [Prediction code](src/benchmark.py) · [Leakage checks](src/check.py)

## Run the examples

Use Python 3.11+ to inspect the saved results without installing packages.

```bash
python run.py --summary
```

<details>
<summary><strong>Redraw the benchmark figures and rerun the independent experiment</strong></summary>

**Collaboration.** Run `python benchmark/render.py` to redraw the two figures from the rounded aggregate tables. The training records and fitting pipeline remain private.

**UCI experiment.** These commands run the models, regenerate four figures and check the evaluation.

```bash
python -m pip install -r requirements.txt
python run.py
```

| Analysis | Inputs | Code and results |
| --- | --- | --- |
| Collaboration · 25 models | [Summary](benchmark/summary.csv) · [Five examples](benchmark/selected.csv) | [Plotting script](benchmark/render.py) · [Full figure](benchmark/overview.svg) |
| UCI · Personal history | [Voting records](data/README.md) | [Prediction code](src/benchmark.py) · [Scores](results/scores.csv) |
| UCI · Five models | [Evaluation design](docs/methods.md) | [Model code](src/compare.py) · [Comparison](results/models.csv) · [Calibration](results/calibration.csv) |

[Model comparison code](src/compare.py) · [Cross-model checks](src/audit.py) · [Data attribution](data/README.md)

</details>
