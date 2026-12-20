# CryoTrust

**Which segmentation mask should a microscopist inspect first?**

[Watch the two-minute demo](https://rulangyuezhao-cmd.github.io/sem-gallery/cryotrust/) · [Read the report](https://rulangyuezhao-cmd.github.io/sem-gallery/cryotrust/CryoTrust.pdf) · [Explore the image gallery](https://rulangyuezhao-cmd.github.io/sem-gallery/gallery/) · [Interactive results](https://rulangyuezhao-cmd.github.io/sem-gallery/gallery/results.html)

CryoTrust ranks existing masks for 2D cryo-FIB scanning electron microscope images. We built it for **Microscopy Hackathon 3, Challenge 1.8**. A reviewer can compare masks against the raw image, inspect a disputed boundary, and see how much a close second choice changes the interpretation.

[Results](#results-on-169-images) · [How it works](#how-it-works) · [Run locally](#run-locally) · [Repository guide](#repository-guide) · [Documentation](docs/README.md) · [Tests](tests/README.md)

![Frame 0012, masks A through D from left to right. The red crack is continuous in C and broken in D.](experiments/top_two/frame-0012.png)

**Follow the red crack down to the orange coating.** In frame 0012, the selector ranked D first. The human edit, C, came second. Zooming in reveals a break in D that is easy to miss in a whole-image score. [See how each model handled this frame](experiments/top_two/README.md).

## Results on 169 images

| What the reviewer has | What the selector did | Grouped cross-validation |
|---|---|---:|
| Four masks, one human edit | Ranked the human edit first | **156/169 (92.31%)** |
| The same four masks | Assigned all four sources correctly | **128/169 (75.74%)** |
| Three model masks only | Picked the closest match to the withheld edit | **108/169 (63.91%)** |
| Three model masks only | Picked within one percentage point of the best overlap | **161/169 (95.27%)** |

The selected model masks averaged **97.06% mean intersection over union (mIoU)**. Always using the strongest single model averaged 95.70%. This overlap score measures pixel agreement with the reference. The 92.31% result measures how often the selector identified the human edit.

We kept 67 groups of similar images intact across folds. Source identification used 20 folds and overlap ranking used 10. The team also used these images to develop features, so performance on new acquisitions remains unknown. [Model card](docs/MODEL_CARD.md) · [Recorded results](source_benchmark.json) · [Replay the evaluation](docs/EVALUATION.md#replay-using-the-source-package)

## How it works

- **Four candidates.** Pairwise logistic regression uses 126 features to rank the likely human edit. Ridge regression then scores the six possible assignments of the remaining model identities.
- **Three candidates.** A 96-tree Extra Trees regressor estimates mIoU. The selector recomputes peer agreement using only the three available masks. Training uses reference labels. Inference needs the fitted model, raw image and masks.
- **Interactive review.** The viewer compares eight image-based scoring rules, including a fixed rule that weights boundary alignment, vacuum uniformity and peer agreement at 50%, 40% and 10%. The learned selectors run separately.

[Selector code](sem_select.py) · [Architecture](docs/ARCHITECTURE.md) · [Feature importance](experiments/feature_importance/README.md) · [Viewer walkthrough](docs/README.md#what-to-look-for-in-the-viewer)

## Run locally

### Check the code without downloading images

Use Python 3.11 in a fresh environment. The tests create synthetic data and exercise the ranking, viewer and offline evaluation code.

```sh
git clone https://github.com/rulangyuezhao-cmd/CryoTrust.git
cd CryoTrust
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt -r requirements-selector.txt
python -m unittest discover
```

In Windows PowerShell, use `.\.venv\Scripts\Activate.ps1` for the activation step. [Run individual tests or check the viewer in Chromium](tests/README.md)

### Explore the images

Download [Dataset 3](https://zenodo.org/records/24786597). Place the manifest at `dataset3/data.csv` and extract the archive so the TIFFs are under `dataset3/data/hackathon/`. From the repository root, build a fresh bundle and start the viewer.

```sh
python demo.py --research-bundle outputs/research
python demo.py --bundle outputs/research
```

Open the [local viewer](http://127.0.0.1:8765/) and choose **Guided demo**. The viewer works without the answer key. For the supervised models, follow the [training and ranking commands](docs/PROOFREAD-RANKING.md#run-the-final-model). Keep the training key and reviewer exports local.

## Repository guide

| Path | Purpose |
|---|---|
| [sem_select.py](sem_select.py) · [selector_validation.py](selector_validation.py) | Train, rank and reproduce the grouped results |
| [demo.py](demo.py) · [viewer/](viewer/) | Run the interactive image comparison and independent review |
| [rank.py](rank.py) · [research_ranking.py](research_ranking.py) | Inspect the fixed baseline and additional scoring methods |
| [evaluation_report.py](evaluation_report.py) | Build the offline dashboard from frozen scores |
| [experiments/](experiments/README.md) | Explore feature removal and the runner-up correction |
| [docs/](docs/README.md) | Find the architecture, model card, viewer instructions and evaluation guides |
| [tests/](tests/README.md) · [GitHub Actions](.github/workflows/checks.yml) | Check ranking, data splits, exports and browser interactions |

## Team and sources

**Discovery in Focus** · Adesh Deshmukh, Chelsea Zhao, Aashritha Narala, Bryson Hedrick, Lilia Kukovska and Nuh Enes Sakallı.

[Original hackathon code snapshot](https://github.com/rulangyuezhao-cmd/sem-gallery/tree/7e4b4490c43f097257964dcf43cb6f7a2c06a169) · This edition groups the guides and tests, adds the fixed baseline and feature analysis, and preserves the submitted selector.

Casper Berger and Michele Darrow released [Dataset 3 v1](https://zenodo.org/records/24786597) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The illustrated examples use cropped images, display scaling and colored overlays. The dataset, answer table and fitted models are excluded.
