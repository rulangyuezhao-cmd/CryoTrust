# CryoTrust model card

[Run the selector](PROOFREAD-RANKING.md) · [Reproduce grouped validation](EVALUATION.md#replay-using-the-source-package) · [Inspect the benchmark](../source_benchmark.json)

## Intended use

CryoTrust helps a reviewer decide which existing segmentation mask to inspect first in a 2D cryo-FIB SEM image. It does not create a segmentation or control a microscope. Inspect the raw image before accepting a mask, especially near a crack or a thin protective coating.

## Choose the candidate set

The caller knows which kind of set is available. The program selects the model by the number of masks. It cannot verify that a supplied set contains a human edit.

| | Four anonymous masks | Three anonymous model masks |
|---|---|---|
| Question | Which candidate did a human edit? | Which candidate is likely to overlap the withheld human reference most closely? |
| Features per mask | 126 for preference, 85 for source assignment | 116, recomputed using only the three model masks |
| Learned model | Pairwise logistic regression, then ridge scoring of the six remaining assignments | Extra Trees regression with 96 trees |
| Output | Relative preference, rank and source where resolved | Predicted mean intersection over union (mIoU) and rank |
| Interpretation | Preference is relative to the other candidates in this image. | Measured overlap requires a separate reference. |

[Inspect the two feature sets](images/architecture.png) · [Read the fitting and ranking code](../sem_select.py)

**Ties.** Equal scores share a rank. Inspect every rank-1 candidate. A tie at the top leaves the four-source assignment unresolved. A tied candidate or an ambiguous identity can have a null source. Three-mask predictions always omit source identity.

## Data and training

The [Dataset 3 release](https://zenodo.org/records/24786597) by Casper Berger and Michele Darrow contains 169 frames with four masks each. The examples use 1024 × 1536 grayscale TIFFs with pixel spacing metadata and aligned integer masks. Classes 0–4 represent background, GIS coating, lamella, defects and vacuum.

Training uses the source key to identify the human edit. In the three-mask task the reference supplies overlap targets. Each target averages class IoU over classes present in either mask, including background when present. The rank command needs only the fitted model, image and candidates. Keep the key local and load only trusted model files.

## Results and limits

The [saved results](../source_benchmark.json) describe grouped cross-validation on this release. The replay reconstructs folds from 67 similarity groups and bit depths. The original per-frame fold assignments were unavailable. A model fitted to all 169 frames is useful for running the interface, but scoring it on those same frames does not reproduce these estimates.

| Held-out measure | Grouped folds | Result |
|---|---:|---:|
| Human edit ranked first | 20 | 156/169 (92.31%) |
| Human edit in the top two | 20 | 169/169 (100%) |
| Every source assigned correctly | 20 | 128/169 (75.74%) |
| Highest measured mIoU selected | 10 | 108/169 (63.91%) |
| Within one percentage point of best | 10 | 161/169 (95.27%) |
| Complete model order correct | 10 | 99/169 (58.58%) |

Mean measured overlap was **97.06%** for the selected masks, **95.70%** for always choosing Model 2 and **97.44%** for choosing with hindsight. A high average can hide a small break at the coating. [Frame 0012](../experiments/top_two/README.md) illustrates a missed human edit and a correct model-only selection on the same image.

- **Shortlists can miss.** The 10-fold sensitivity run placed the edit in the top two on 168/169 frames. The 20-fold result offers no guarantee for a new image.
- **Shared errors can escape detection.** A defect missing from every mask may leave no disagreement signal. Check the raw SEM.
- **Bit depth needs further study.** The [eight 16-bit validation cases](EVALUATION.md#inspect-16-bit-validation-cases-without-a-key) belong to an earlier fixed-rule experiment. They do not measure the supervised selector’s reliability on new 16-bit images.
- **Generalization remains open.** Feature design used the same released frames. Similarity groups cannot establish specimen independence. New acquisitions and expert review are needed before relying on the method outside this setting.

For the eight image-based viewer methods, see the [guided demo](DEMO.md). Those methods run separately from the two fitted models.
