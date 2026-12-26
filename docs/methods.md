# How much can other choices tell us?

[Project overview](../README.md) · [Data attribution](../data/README.md) · [Model code](../src/compare.py)

This experiment asks how much information about an individual is useful when the prediction target stays the same. All results on this page come from UCI voting records. The collaborative benchmark uses different data.

**Example.** Suppose the target is one member’s vote on issue 7. With no history, the model uses the voting rate on issue 7 among training members. With two other votes, it gives more weight to people who voted similarly on those issues. The target member’s vote on issue 7 stays hidden in every condition.

## One target set, four amounts of information

I repurposed the [UCI Congressional Voting Records dataset](../data/README.md) to predict a recorded yes/no vote. I discarded party affiliation. Each member is held out of the reference pool, then zero, two, four or eight other votes from that member are revealed at prediction time.

![Accuracy and Brier loss by number of votes revealed](../results/figure.svg)

**The first two revealed votes made the largest difference.** Mean member accuracy rose from 56.4% to 75.6%. Revealing six more votes brought it to 79.3%. With eight votes, the paired gain over no history was 22.9 percentage points (95% member-bootstrap interval 20.9 to 24.8).

The comparison holds the target votes fixed. Otherwise, apparent improvement might come from evaluating an easier subset of members. These votes share a political context and are not time ordered. The result measures reconstruction of hidden choices within this set of issues, not forecasting a future vote or predicting a patient's behavior.

## How the model works

1. Hold out people in five folds. Remove unknown responses from the target set.
2. Without history, predict the fraction voting yes on the same issue in the training fold.
3. With history, weight reference members by agreement on other issues. Never expose the target to the similarity calculation.
4. Average accuracy and Brier loss within each member, then across members. Bootstrap members in pairs across conditions.

[Source and attribution](../data/README.md) · [Aggregate scores](../results/scores.csv)

## Which model performs best with eight votes?

I compared four history-aware predictors with the issue-only baseline. The similarity model reached 79.32% accuracy. Logistic regression reached 79.13%. Their paired difference (logistic minus similarity) was **−0.19 percentage points** with a 95% bootstrap interval from −1.02 to +0.62 points. This comparison provides little evidence for ranking those two models by accuracy.

![Five models scored on identical prediction targets](../results/models.svg)

[Full results and differences](../results/models.csv) · [Fold breakdown](../results/folds.csv) · [Model code](../src/compare.py)

## When is a confident model wrong?

Naive Bayes classified 78.55% of votes correctly but assigned overly extreme probabilities. Among the 2,589 votes in its top probability bin, it predicted a mean yes probability of **99.3%**. The observed fraction was **87.3%**. Correlated votes are one possible reason that treating the evidence as conditionally independent can overstate certainty.

![Reliability diagrams for similarity, naive Bayes and extra trees](../results/calibration.svg)

[All five calibration tables](../results/calibration.csv)

## Does history help on every issue?

With similarity weighting, the gain over the issue-only baseline ranged from **0.0 to 41.5 percentage points**. On issue 16 both models obtained 81.3% accuracy. Their Brier losses were 0.153 for the baseline and 0.121 for similarity. The probability estimates improved even though the share of correct binary decisions stayed the same.

![Accuracy difference for each of the 16 issues](../results/issues.svg)

[Issue-level results](../results/issues.csv) · [How votes are coded](../data/README.md)

## Reproduction

Run `python run.py` after installing the dependencies. See the [prediction script](../src/benchmark.py), [leakage tests](../src/check.py), [cross-model checks](../src/audit.py) and [figure code](../src/plot.py).


## Technical appendix

### What changes across conditions?

A split by person and a split by response can simultaneously change who appears in training, which items appear in testing and how much history is available. Here every reference pool excludes the query member. The only change is the amount of that member’s other observed responses supplied at prediction time. This is an independent illustration of one aspect of personalization.

### Records and eligibility

Rows identify members and columns identify 16 issues. We omit unknown positions. A member needs at least nine observed positions to supply one target plus eight other votes. Of the 435 members, 431 qualify for testing. The four remaining members can still contribute training votes. In total, 6,558 known choices are each predicted under all four conditions.

### Model

Each prediction uses only training members with an observed response to the target issue. Let m be the number of matching positions and n the number of overlapping observations on the revealed issues. The similarity weight is ((m + 1) / (n + 2))⁴. Smoothing reduces the influence of short coincidences. The fixed exponent emphasizes stronger matches. A weighted mean of the training responses estimates the probability of a yes vote. With zero history all weights are identical. A probability of 0.5 or higher predicts yes.

### Evaluation

Seed 418 controls fold assignment and a random permutation of the other observed votes for each target. The first 2, 4 and 8 positions form nested histories. There is one history draw per target. Each target is masked separately, so a vote can be context for a different target. No model is updated on held-out answers.

Accuracy scores the binary prediction. Brier loss averages squared probability error. Each member receives equal weight, regardless of missingness. Seed 311 controls 2,000 bootstrap draws of the 431 members. The reported limits are percentile intervals for paired accuracy differences relative to zero history, conditional on this split, history draw and set of items. They do not measure uncertainty from retraining or new issues.

### Limits

The voting records use grouped dispositions. Missingness may be informative. The sample is from one legislature and one period. Party is omitted, but correlated voting patterns can still convey party information. Neither the design nor the findings establish a causal effect.

### Supervised comparisons

The comparison script replays the same five folds and query histories as the main analysis with k = 8. There is no party feature. Training histories use a separate seed (700 + 16 × fold index + issue index, both zero-based). A member needs at least eight other observed votes to create one masked training example for the target issue. The issue rate and similarity estimators can also use reference members with shorter records. Thus the target sets match exactly while reference eligibility depends on the method.

For each target, drop its column and encode each remaining vote as two indicators for no and yes. Both indicators are zero for hidden or missing positions. The supervised models see 30 predictors. We use one mask per training member per target and keep parameters fixed across folds.

| Classifier | Configuration |
| --- | --- |
| Bernoulli naive Bayes | Laplace smoothing of 1 |
| Logistic regression | L2 penalty, C = 1, maximum 500 iterations |
| Extremely randomized trees | 100 trees, at least 3 observations per leaf, square-root feature sampling |

The code fits 240 supervised estimators (3 × 16 × 5). The bootstrap uses member-level paired differences against similarity. These exploratory intervals have no multiple-comparison adjustment. Calibration and fold diagnostics pool votes directly and therefore need not reproduce the equal-member summary by simple averaging. Bins are left-closed at multiples of 0.1, with 1 included in the last bin. The four analyses share the same out-of-fold predictions.

The comparison is conditional on this mask draw. Sensitivity to a new history draw, a later legislature or future votes would require new evaluations. The data file and all reported issue indices follow the [UCI record order](../data/README.md).

[Back to project](../README.md)
