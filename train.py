"""Reproduce the two HumanChess logistic models."""

import gzip
import json
import random
import argparse
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score

ROOT = Path(__file__).resolve().parent


def features(row):
    site, mode, rating, legal, ply, check, capture, gives_check, piece, _ = row
    return [
        np.log(legal),
        min(ply, 80) / 40,
        ply < 12,
        check,
        capture,
        gives_check,
        *[piece == kind for kind in "pnbrq"],
        mode == "bullet",
        site == 1 and mode == "rapid",
        (rating - 1500) / 500,
    ]


def fit(path):
    with gzip.open(path, "rt") as stream:
        data = [json.loads(line) for line in stream]
    random.Random(53).shuffle(data)
    models, metrics = [], {}
    for site, name in enumerate(["Lichess", "Chess.com"]):
        rows = [r for r in data if r[0] == site]
        x = np.asarray([features(r) for r in rows])
        y = np.asarray([r[-1] for r in rows])
        n = len(rows) // 5
        model = LogisticRegression().fit(x[n:], y[n:])
        probabilities = model.predict_proba(x[:n])[:, 1]
        metrics[name] = dict(
            train=len(rows) - n,
            test=n,
            auc=float(roc_auc_score(y[:n], probabilities)),
            brier=float(brier_score_loss(y[:n], probabilities)),
            baseline_brier=float(brier_score_loss(y[:n], np.full(n, y[n:].mean()))),
        )
        models.append([*model.intercept_, *model.coef_[0]])
    return models, metrics


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=ROOT / "positions.jsonl.gz")
    parser.add_argument("--update-app", action="store_true")
    args = parser.parse_args()
    models, metrics = fit(args.data)
    print(json.dumps(metrics, indent=2))
    if args.update_app:
        file = ROOT / "app.js"
        lines = file.read_text(encoding="utf8").splitlines(keepends=True)
        (idx,) = [i for i, line in enumerate(lines) if line.startswith("const models=")]
        lines[idx] = "const models=" + json.dumps(models) + "\n"
        file.write_text("".join(lines), encoding="utf8")
