# Which features help identify the human-proofread mask?

Both grouped protocols recovered **156 of 169 first picks (92.31%)** across 67 similarity groups. Removing F97 produced the largest increase in pairwise log loss in both runs. Its removal cost one net first pick in 10-fold CV and zero in 20-fold CV.

![Top ten by increase in pairwise log loss](top10.png)

[10-fold ranking](rank10.csv) · [20-fold ranking](rank20.csv) · [10-fold details](folds10.csv) · [20-fold details](folds20.csv)

## Two ways to read the rankings

**First-pick accuracy** measures how often the highest-scoring candidate is human. The CSV files are sorted by this metric with tied ranks. Positive net loss means fewer correct picks after removal. Each pick is 0.592 percentage points. Lost and gained count flips in each direction.

| Protocol | Largest net loss | Features hurting accuracy when removed | Unchanged | Improved |
|---|---|---:|---:|---:|
| 10-fold | 1 pick each for F96, F97 and F126 | 3 | 66 | 57 |
| 20-fold | 2 picks for F36 | 11 | 53 | 62 |

**Pairwise log loss** measures how strongly the model favors the human over each alternative. The plots rank by the increase in this loss after removal, averaged over 507 held-out comparisons. The horizontal bars start at zero. Positive values mean the feature helped. Negative values mean omitting it reduced loss. Rank changes can occur even when the top pick stays fixed.

F97 measures wide horizontal image contrast across rightward mask boundaries at disputed pixels. F96 uses adjacent pixels. F126 counts vertical transitions in the vacuum indicator on a log scale. F36 counts pixels where only this candidate gives its label. F39 counts isolated pixels in that unique-label map and F50 measures the mean normalized column of unique pixels.

No feature reduced first-pick accuracy when removed in both protocols. Correlated features can substitute for each other. The splits reuse the same images and these 126 comparisons are exploratory. Evaluate any proposed feature selection inside a new training loop before claiming a gain.

## Reproduction

Run python analyze.py from a directory holding the private development-private.npz (features, identity, groups, fold10, fold20) and local-stage.npy (41 additional columns in matching image and candidate order). Use NumPy and scikit-learn 1.6.1. Run `python experiments/feature_importance/plot.py` from the repository root with Pillow to regenerate the top-ten and full 126-feature charts from the published CSVs.

The [selector](../../sem_select.py) standardizes each column across four masks within each image using SD plus 1e-7. Each training image supplies three human-minus-model differences and their negatives. Fit L2 logistic regression with C = 0.03 and no intercept. Rank masks by the dot product of standardized features with fitted coefficients. For each human-minus-model difference d and coefficient vector w, loss is log(1 + exp(−dᵀw)).

Each outer fold fits one baseline and 126 separate leave-one-feature-out models, with no group crossing the training boundary. Fold files use ID 0 for the baseline. Mean weights are signed averages of the full-model coefficients across folds. The model and training caches are unchanged.
