# Testing CryoTrust

[Project overview](../README.md) · [Documentation](../docs/README.md) · [GitHub Actions workflow](../.github/workflows/checks.yml)

Run these checks from the repository root in an [activated Python 3.11 environment](../README.md#check-the-code-without-downloading-images). The tests use synthetic examples and local fixtures. You can leave Dataset 3 and the answer key out of the checkout.

```sh
python -m pip install -r requirements-ci.txt -r requirements-selector.txt
python -m unittest discover -v
```

## Run a focused check

| What changed | Tests to inspect | What they check |
|---|---|---|
| Mask ranking | [Selector](test_sem_select.py) · [Fixed rule](test_submission.py) | Equal scores, ambiguous source assignments and candidate order |
| Validation | [Groups and folds](test_grouped_validation.py) · [Evaluation](test_evaluation.py) | Split contamination, incomplete references and inconsistent benchmark counts |
| Image review | [Viewer](test_viewer.py) · [16-bit images](test_bit16_validation.py) | Overlay alignment, mask labels and review flags |
| New scoring rules | [Experiments](test_experiments.py) · [Research ranking](test_research_ranking.py) | Method registration, score handoff and bundle construction |

For example, after changing ranking or validation logic, run the two suites together.

```sh
python -m unittest -v tests.test_sem_select tests.test_grouped_validation
```

## Check the browser separately

The [browser suite](viewer_smoke.py) starts a temporary local server. It runs separately from `unittest discover` and covers the viewer, saved reviews, downloads and offline dashboard.

```sh
python -m playwright install --only-shell chromium
python -m unittest -v tests.viewer_smoke
```

See the [viewer guide](../docs/VIEWER.md#run-the-pull-request-checks-locally) for Linux dependencies. To reproduce the reported model scores on real images, use the [grouped evaluation guide](../docs/EVALUATION.md#replay-using-the-source-package).
