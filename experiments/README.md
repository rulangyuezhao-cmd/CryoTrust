# Selector experiments

[Project overview](../README.md) · [Model card](../docs/MODEL_CARD.md) · [Reproduce the grouped results](../docs/EVALUATION.md#replay-using-the-source-package)

| Question | Finding | Evidence |
|---|---|---|
| Which measurements helped identify human edits? | Removing the contrast measurement F97 had the largest effect on pairwise log loss under both fold settings. The first choice often stayed the same. | [Feature importance and 126-feature rankings](feature_importance/README.md) |
| Should the selector reconsider its first choice? | A correction recovered one additional image with 20 folds. With 10 folds, it recovered none. The team kept the original selector. | [Runner-up experiment and example](top_two/README.md) |

The published tables and illustrations are viewable directly. Rebuilding these two exploratory studies requires development caches. For the standard selector, use the [training guide](../docs/PROOFREAD-RANKING.md).
