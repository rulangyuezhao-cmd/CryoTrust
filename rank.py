"""One-command, key-free fixed ranking for Dataset 3."""
import argparse
import csv
from pathlib import Path

import numpy as np

from research_ranking import alignment
from quality import rank_masks, dataset_reader

WEIGHTS = {"boundary": 50, "vacuum": 40, "peer": 10}


def points(values, weight):
    """Rescale only across the current frame. A constant feature adds zero."""
    x = np.asarray(values, dtype=float)
    if not np.isfinite(x).all():
        raise ValueError("Non-finite feature")
    span = np.ptp(x)
    return weight * (x - x.min()) / span if span else np.zeros_like(x)


def score(image, masks):
    rows, _ = rank_masks(image, masks)
    lo, hi = np.percentile(image, [1, 99])
    gray = np.clip((image.astype(float) - lo) / max(hi - lo, 1.0), 0, 1)
    features = []
    for row in sorted(rows, key=lambda r: r["label"]):
        mask = masks["ABCD".index(row["label"])]
        vacuum = gray[mask == 4]
        if not vacuum.size:
            raise ValueError(f"Missing vacuum in mask {row['label']}. Review manually.")
        jump = alignment(gray, mask)
        outer = row["contrast"]
        features.append(dict(boundary=(outer + jump) / 2 if jump is not None else outer,
                             vacuum=-vacuum.std(), peer=row["peer"]))
    columns = {k: points([r[k] for r in features], w) for k, w in WEIGHTS.items()}
    ranked = []
    for j, label in enumerate("ABCD"):
        terms = {k: v[j] for k, v in columns.items()}
        ranked.append(dict(label=label, score=sum(terms.values()), **terms))
    ranked.sort(key=lambda r: -r["score"])
    for row in ranked:
        row["rank"] = 1 + sum(r["score"] > row["score"] for r in ranked)
    return ranked


def run(root, out):
    with (root / "data.csv").open(encoding="utf-8-sig") as stream:
        cases = list(csv.DictReader(stream))
    ids = [r["image_id"] for r in cases]
    if not ids or len(set(ids)) != len(ids) or not all(ids):
        raise ValueError("Expected unique nonempty image IDs")
    results, queue = [], []
    with dataset_reader(root) as load:
        for case in cases:
            ident = case["image_id"]
            rows = score(*load(case))
            for position, row in enumerate(rows, 1):
                row["shared_rank"] = row.pop("rank")
                row["rank"] = position
            results.extend(dict(image_id=ident, **r) for r in rows)
            queue.append(dict(image_id=ident, gap=rows[0]["score"] - rows[1]["score"],
                              shortlist="".join(r["label"] for r in rows if r["shared_rank"] <= 2)))
    out.mkdir(parents=True, exist_ok=False)
    queue.sort(key=lambda r: r["gap"])
    for name, rows in [("ranking", results), ("priority", queue)]:
        with (out / f"{name}.csv").open("x", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    run(args.root, args.out)
