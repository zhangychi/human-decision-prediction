# Comparing 25 baselines across task families

[Project overview](../README.md) · [Selected numerical summaries](selected.csv)

Preliminary results from the collaborative benchmark. All models used the same test split for each task.

| Task | Eligible splits | Metric | Highest median |
| --- | ---: | --- | --- |
| Discrete choices | 682 | Accuracy | 66.67% · Four-way tie |
| Numerical responses | 537 | Relative MAE reduction | 3.27% · Linear SVR |
| Anagrams | 41 | Character edit similarity | 52.10% · Spline GAM |

The four models tied on accuracy at the reported precision were averaged SGD, Spline GAM, RBF features with SGD and Extra Trees. Equal medians can hide differences in which tasks each model handled well.

For anagrams, changing the metric changed the leading model. Spline GAM produced the closest spelling on the edit measure, while the linear model most often matched the participant’s exact response (16.28%).

![All 25 models with median accuracy, relative MAE reduction and character edit similarity](overview.svg)

[25-model summary](summary.csv) · [Regression and allocation figure](breakdown.svg) · [Figure code](render.py)

## Why separate the task families?

Among the 537 eligible numerical splits, 469 involved regression and 68 involved allocations. For XGBoost, the pooled median reduction in error was 3.01%. That figure describes the middle split in a collection dominated by regression tasks. It tells us little about a new allocation problem.

| Model | Regression | Allocation | Splits beating the constant |
| --- | ---: | ---: | ---: |
| XGBoost | +6.05% | −15.87% | 295 / 537 |
| Linear SVR | +5.17% | −0.23% | 329 / 537 |
| Huber | +3.58% | +1.01% | 380 / 537 |

Positive values indicate lower median relative error. The win count combines both families. Each median is computed from the split-level values, so averaging the two task medians cannot recover the pooled median.

## Does the regression advantage persist for new participants?

Only just. Across all 334 eligible between-participant regression splits, XGBoost reduced MAE by a median of 0.08%. Its median reduction on 68 allocation splits was −15.87%. All allocation splits in this comparison hold out participants.

| Regression datasets | New participants | Returning participants |
| --- | ---: | ---: |
| All eligible in each column | +0.08% (334) | +16.55% (135) |
| Same 135 datasets in both columns | +8.17% | +16.55% |

Restricting the comparison to matched datasets changes the answer. On 98 of 135 datasets, the relative improvement was greater for returning participants. The median paired difference was 8.79 percentage points. It is computed within each dataset before taking the median. The prediction targets and training data can also change across splits.

[XGBoost split summaries](xgboost_splits.csv) · [Independent history experiment](../examples/voting_prediction/README.md)

## Reading the table

The rows are model families. Depending on the prediction target, a family can use different classification and regression estimators. The linear row uses SVM for classification and SVR for numerical prediction. An adapted model name describes the implementation used in the project. It does not claim exact replication of a published architecture.

## Evaluation population

- One dataset contributed two splits with unresolved response coding. Both were excluded from the main analysis. The remaining 1,261 splits include 682 classification, 538 numerical and 41 anagram splits.
- One numerical split had zero constant error. Its relative improvement is undefined. All relative MAE summaries therefore use 537 splits.
- Each split receives equal weight in the reported medians. The same dataset can contribute multiple splits. The split counts are not counts of independent participants.
- The K-means prototype used fewer distinct clusters than requested in 216 runs. Interpret that row with this implementation caveat in mind.

## Scores

**Accuracy** is the fraction of correctly predicted choices within a test split. Class counts and difficulty vary across datasets. A median of 66.67% should not be read as a pooled probability of a correct decision.

**Relative MAE reduction** is 100 × (1 − model MAE / constant MAE), computed within each eligible split before taking the median. The reference uses the training target median, with allocation predictions constrained to be nonnegative and sum to 100. The wins column counts strict improvements. Ties do not count.

**Character edit similarity** is one minus the edit distance divided by the length of the longer response, expressed as a percentage. Exact match counts only identical responses. Both measure agreement with the human answer, even if that answer is incorrect.

## Why these five rows?

The breakdown includes the leader in median numerical improvement, the leader in frequency of improvement, the top edit-similarity model and two tree ensembles with different profiles across numerical task families. The selection is descriptive. There is no significance test or claim of general superiority.

The CSVs contain rounded summaries. The plotting script uses only the standard library. It regenerates the graphics, not the private experiments. The separate UCI example includes training and evaluation code.

[Return to the project](../README.md)
