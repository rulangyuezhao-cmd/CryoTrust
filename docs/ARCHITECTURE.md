# CryoTrust architecture

The [viewer](DEMO.md) compares image-based scores. The [selector](PROOFREAD-RANKING.md) ranks a supplied set with a fitted model. The [offline dashboard](EVALUATION.md) brings the results together for evaluation.

## From image to decision

```mermaid
flowchart TD
    frame["SEM image + candidate masks"] --> viewer["Eight image-based rules"]
    frame --> inference["Fitted selector"]
    viewer --> ui["Review queue + image overlays"]
    viewer --> freeze["Frozen rankings and split"]
    inference --> ranks["Preference ranks or predicted mIoU"]
    freeze --> eval["Offline evaluation"]
    reference["Reference key"] -.-> eval
    eval --> dashboard["Aggregate dashboard"]
    benchmark["Saved selector benchmark"] --> dashboard
    classDef source fill:#0c2839,color:#ffffff,stroke:#0c2839
    classDef result fill:#dff5f1,color:#074d47,stroke:#138578
    classDef review fill:#fff0d6,color:#663b08,stroke:#b57218
    class frame source
    class ui,ranks,dashboard result
    class reference,benchmark review
```

- **Interactive review.** [app.py](../app.py) serves the local interface. [viewer_data.py](../viewer_data.py) assembles the catalog. The research bundle adds Boundary Blend and Chelsea 50/40/10 to the six default methods. The viewer uses no reference key.
- **Supervised inference.** [sem_select.py](../sem_select.py) reads a fitted model, an image and the supplied masks. The four-mask path ranks possible human edits and assigns the remaining identities. The three-mask path estimates overlap. See the [model card](MODEL_CARD.md) for how ties work.
- **Offline reporting.** [evaluation_report.py](../evaluation_report.py) checks the frozen experiment and reference. It includes the saved supervised results only when the benchmark checks pass. Changing the viewer method does not refit the selector.

## Independent review

```mermaid
flowchart TD
    raw["Inspect raw SEM"] --> record["Save observation"]
    record --> compare["Compare A–D"]
    compare --> decision{"Enough evidence?"}
    decision -->|Yes| pick["Choose a mask"]
    decision -->|No| defer["Defer"]
    pick --> save["Save decision"]
    defer --> save
    classDef source fill:#0c2839,color:#ffffff,stroke:#0c2839
    classDef result fill:#dff5f1,color:#074d47,stroke:#138578
    classDef review fill:#fff0d6,color:#663b08,stroke:#b57218
    class raw source
    class save result
    class decision review
```

Open [independent review](INDEPENDENT.md) in a fresh session before looking at the rankings. Saving the initial observation unlocks the masks. Finish the review before revealing results. Keep exports with reviewer notes private.

## Grouped validation

[selector_validation.py](../selector_validation.py) reconstructs supervised folds from group IDs and bit depths. It checks that no group crosses the training and held-out boundary. The original fold file was unavailable. The replay uses seed 18169 and the 67 similarity groups from the released frames.

```mermaid
flowchart TD
    groups["169 frames · 67 similarity groups"] --> split["Hold out whole groups in each fold"]
    split --> train["Training frames and targets"]
    split --> test["Held-out images and candidates"]
    train --> fit["Fit on training groups"]
    fit --> predict["Rank held-out candidates"]
    test --> predict
    predict --> check["Compare predictions with reference"]
    truth["Held-out targets"] -.-> check
    check --> summary["Pool out-of-fold results"]
    classDef source fill:#0c2839,color:#ffffff,stroke:#0c2839
    classDef result fill:#dff5f1,color:#074d47,stroke:#138578
    classDef review fill:#fff0d6,color:#663b08,stroke:#b57218
    class groups source
    class summary result
    class truth,check review
```

For the three-mask task, the evaluation harness uses the known identities to exclude the human mask before computing peer features. It measures overlap against the withheld reference for scoring. The model never receives that mask as a candidate in this task.

| Study | Unit held out | Question |
|---|---|---|
| Four-mask identification | One of 20 grouped folds, repeated with 10 | Did the human edit rank first, and did every identity match? |
| Three-mask ranking | One of 10 grouped folds | How close was the selected mask to the best measured overlap? |
| Earlier fixed-rule comparison | 51 frames in 19 groups after development on 118 frames | How did the selected fixed rule perform on the retrospective split? |

[Reproduce the grouped evaluation](EVALUATION.md#replay-using-the-source-package). Similar images stay together, but the same release informed feature design. These results cannot establish performance on new acquisitions.

## Data relationships

This diagram describes the files for a grouped viewer snapshot. Each frame belongs to one group and has four candidate slots. Each method produces four score rows and one queue entry per frame. A slot such as A identifies a mask within its own frame only.

```mermaid
erDiagram
    SIMILARITY_GROUP ||--|{ FRAME : contains
    FRAME ||--|{ MASK : supplies
    MASK ||--|{ SCORE : receives
    METHOD ||--|{ SCORE : computes
    METHOD ||--|{ QUEUE_ENTRY : orders
    FRAME ||--|{ QUEUE_ENTRY : appears_in
    style FRAME fill:#dff5f1,stroke:#138578,color:#074d47
    style METHOD fill:#fff0d6,stroke:#b57218,color:#663b08
```

| File | What one row represents | Fields to follow |
|---|---|---|
| `data.csv` | One SEM image and its four candidate paths | `image_id`, `image`, `label_A` through `label_D` |
| `split.csv` | A frame in the retrospective partition | `image_id`, `group`, `bits`, `split` |
| `<method>/ranking.csv` | One candidate scored in one frame | `run_id`, `method`, `image_id`, `label`, `method_score`, `rank`, `tied_first` |
| `<method>/priority.csv` | One review queue entry for that method | `image_id`, `gap`, `mean_disagreement` |

Within a single frozen run, join the queue and scores by method directory and image ID. The full release yields 676 score rows and 169 queue entries per method. Keep scores within their own method and frame.
