# CryoTrust documentation

[Project overview](../README.md) · [Two-minute video](https://rulangyuezhao-cmd.github.io/sem-gallery/cryotrust/) · [Two-page report](https://rulangyuezhao-cmd.github.io/sem-gallery/cryotrust/CryoTrust.pdf)

## Choose a workflow

| Goal | Guide | Code |
|---|---|---|
| Learn how the viewer, selector and offline reports fit together | [Architecture](ARCHITECTURE.md) | [Viewer data](../viewer_data.py) |
| Train the two selectors or rank new masks | [Training and inference](PROOFREAD-RANKING.md) · [Model card](MODEL_CARD.md) | [Selector](../sem_select.py) |
| Compare eight image-based rules | [Guided demo](DEMO.md) · [Viewer controls](VIEWER.md) | [Launcher](../demo.py) · [Client](../viewer/) |
| Review raw images before seeing the scores | [Independent review](INDEPENDENT.md) | [Review interface](../viewer/independent.js) |
| Reproduce grouped validation | [Evaluation](EVALUATION.md#replay-using-the-source-package) | [Fold replay](../selector_validation.py) · [Reference counts](../source_benchmark.json) |
| Add another ranking method | [Integration guide](INTEGRATION.md) | [Scoring rules](../research_ranking.py) |
| Check a change without downloading Dataset 3 | [Test guide](../tests/README.md) | [GitHub Actions workflow](../.github/workflows/checks.yml) |

## What to look for in the viewer

**Frame 0015.** Select *Chelsea 50/40/10*. The three bars explain why B ranked ahead of D. Only 0.00065 separates their vacuum standard deviations. Rescaling that difference within the frame gives it a large share of the score gap.

![Frame 0015 with score contributions and an overlay on the raw SEM image](images/cryotrust-viewer.png)

**Frame 0085.** Compare B and D and select *Differences only*. Check the lower edge against the raw image. The candidates disagree on 156,515 pixels, or 9.95% of the frame.

![Mask comparison with the lower region highlighted](images/cryotrust-comparison.png)

**Offline dashboard.** The 20-fold result contains 13 incorrect first choices. In eight of them, the selector chose Model 3. Rows describe the actual source and columns describe the prediction.

![The source confusion matrix and a selected error cell](images/cryotrust-selector.png)

## Experiments

- [Feature importance](../experiments/feature_importance/) reports the effect of removing each of the 126 preference features under two fold settings.
- [Runner-up correction](../experiments/top_two/) explains why the team kept the original selector after a one-frame improvement failed to repeat.

Both studies include aggregate results. Their optional research scripts use intermediate caches from development. The [standard validation replay](EVALUATION.md#replay-using-the-source-package) starts from the released images, manifest and local training key.
