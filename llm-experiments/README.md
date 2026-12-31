# How the LLM designs a predictor

[Overview](../README.md) · [Study design](design.csv) · [Validation](validation.csv) · [Pilot test results](pilot.csv)

The LLM proposes how to fit a predictor. It can choose an estimator, combine estimators or specify a training procedure within a restricted Python interface. A local evaluator controls the records, preprocessing, execution and scoring. The research question is whether repeated feedback helps the LLM choose models that generalize to new decisions.

## Expansion design

The 100 datasets form a quota sample from the [larger benchmark](../benchmark/README.md). Selection used seed 42, one split per dataset and no pilot datasets. Eligible datasets had complete runs for all 25 baselines, without fallback or training subsampling, and inputs compatible with the training interface. The quotas limit how far these findings can generalize to the full benchmark.

| Task | Single item, between | Multiple items, between | Multiple items, within | Total | Metric |
| --- | ---: | ---: | ---: | ---: | --- |
| Binary choice | 42 | 9 | 3 | 54 | Accuracy ↑ |
| Numerical regression | 10 | 16 | 11 | 37 | MAE ↓ |
| Allocation | 6 | 0 | 0 | 6 | MAE ↓ |
| Anagram response | 0 | 2 | 1 | 3 | Character edit similarity ↑ |
| **Total** | **58** | **27** | **15** | **100** | |

The design contains 75,242 training rows, 27,192 validation rows and 27,158 planned test rows. These counts refer to responses. The [nine nonempty cells](design.csv) include row counts and the number of datasets with separate participant indicator columns.

- **Between participants.** The training and evaluation participants differ. Questions may recur across partitions.
- **Within participants.** Fourteen datasets hold out items for returning participants. One uses trial order within each participant. Only the latter imposes a trial sequence.
- **Identifiers.** Both sides receive the same underlying fields. Participant and question indicators are fitted on training records. Constant IDs and IDs seen only once do not get their own columns. Only 37 datasets retain any participant columns. A within-participant split need not provide a usable participant indicator.

### Progress as of 30 December 2026

All 100 sets passed checks of the training and validation inputs and 2,500 baseline runs. The last saved checkpoints contain eight completed five-round selections and two valid rounds on a ninth dataset. The test phase has not started. Planned row counts are provided for scale only.

After all datasets reach a selection or a documented skip, the procedure locks the choices. It then evaluates all five frozen models for each completed dataset on held-out inputs. The validation winner stays the primary comparison. The planned secondary analysis compares first-round and selected-round performance within each task, without feeding test scores back into the search.

## Pilot protocol

1. **Describe the task.** Start a separate conversation for each dataset. Provide the outcome definition, feature descriptions, training summaries, allowed libraries and metric. The LLM receives no individual records, target arrays, baseline scores or test feedback.
2. **Propose and fit.** The LLM supplies a restricted fitting function. A local process trains it on fixed inputs and stores a frozen predictor. A separate process handles inference.
3. **Return feedback.** Report the validation score and runtime, or a concise error message. Request five valid submissions. Three cumulative failures trigger a skip. Duplicate but valid submissions count as rounds.
4. **Select independently.** Maximize accuracy or character edit similarity, and minimize mean absolute error (MAE). Resolve validation ties by earliest candidate round or lowest baseline ID. Lock the choices before scoring the selected models on the test set. There is no refit on the combined training and validation sets.

The pilot used the same five datasets during earlier development. It is an exploratory comparison. A candidate can be an ensemble. Five feedback rounds and a library of 25 baselines represent different search budgets, even when both sides see the same underlying inputs.

### One rerun and one tie

The first information-sharing run reached the failure limit. A revised parser ignored blank lines in the response header and reused the original first response. Four more calls completed the five valid rounds. The test score comes from that rerun. The other four tasks come from the original run.

On the anagram task, rounds three and four both reached an edit similarity of 0.628655 on validation. The tie rule selected round three. The model predicts a representation learned from training answers, and a fixed decoder returns text. For donation allocation, outputs are constrained to be nonnegative and sum to 100.

### Follow-up on frozen models

The original pilot scored the validation winner on each test split. A later audit evaluated the other saved rounds on the same examples. These retrospective scores were unavailable during selection and never changed the winners. Comparing the first round with the validation winner gives two improvements, two unchanged scores (including one first-round selection) and one decline. This small development sample cannot establish the average benefit of feedback.

| Task | Round 1 test | Selected round | Selected test |
| --- | ---: | ---: | ---: |
| Intertemporal choice ↑ | 57.38% | 5 | 61.86% |
| Information sharing ↑ | 68.02% | 5 | 68.02% |
| Donation allocation ↓ | 20.63 | 5 | 20.40 |
| Numerical estimation ↓ | 275,703 | 1 | 275,703 |
| Anagram response ↑ | 0.5897 | 3 | 0.5810 |

[All five rounds on held-out responses](followup.csv) · [Validation trajectories](validation.svg)

### What the checks establish

The private audit compared all 15 train, validation and test partitions for the five tasks. Sample order, original feature values and labels matched. It checked 125 baseline records and recomputed scores for 300 validation and test prediction files, including the archived round-level predictions. The archived predictions from other rounds play no role in selection. Different model families can encode the same inputs differently.

The public [selection script](../src/selection.py) works at the aggregate level. It reads the 25 candidate and 125 baseline validation scores first, then checks the selected models against the five held-out pairs. It cannot reproduce private training runs or verify row-level data from these tables alone.

| File | Unit | Interpretation |
| --- | --- | --- |
| [design.csv](design.csv) | Task family × split | Expansion only. Zero-count cells omitted. |
| [validation.csv](validation.csv) | Pilot task × model | Candidate indices are rounds 1–5. Baseline IDs follow the row order of [summary.csv](../benchmark/summary.csv), starting at 1. |
| [pilot.csv](pilot.csv) | One selected pair per pilot task | Accuracy and similarity are fractions. MAE uses each task’s original units. |

The [follow-up table](followup.csv) is kept separate from both selection and the main results. The code reports positive differences when the LLM-designed candidate performs better. Subtract baseline from candidate for accuracy and similarity. Reverse the subtraction for error. Avoid averaging these quantities across metrics.
