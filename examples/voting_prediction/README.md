# How much do two other votes reveal?

[Project overview](../../README.md) · [Methods and figures](../../docs/methods.md) · [UCI data and license](../../data/README.md)

This independent experiment uses public roll-call votes to hold the target decisions fixed while changing the amount of personal history available. The LLM pilot and the 100-dataset study use separate data.

| Other votes revealed | Mean accuracy per member | Gain over no history |
| ---: | ---: | ---: |
| 0 | 56.4% | — |
| 2 | 75.6% | +19.2 points |
| 4 | 78.1% | +21.7 points |
| 8 | 79.3% | +22.9 points |

![Accuracy and Brier loss as more votes are revealed](../../results/figure.svg)

The targets are 6,558 recorded votes by 431 US House members. I withheld party affiliation. Other votes help reconstruct a hidden vote on the same set of issues. This design cannot establish future voting accuracy.

## Run from the repository root

```bash
python -m pip install -r requirements.txt
python run.py
```

The code uses the included public data. It regenerates the figures and checks that the target vote stays hidden. A full run needs no model API access.

[Prediction code](../../src/benchmark.py) · [Five models](../../src/compare.py) · [Leakage tests](../../src/check.py) · [Scores](../../results/scores.csv) · [Calibration](../../results/calibration.csv)
