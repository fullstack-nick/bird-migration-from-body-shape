"""Check the frozen test membership and reproduce AP from the published scores."""

import csv
from itertools import groupby
from math import isclose, isfinite
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def read_rows(relative_path):
    with (ROOT / relative_path).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def average_precision(predictions, column):
    # Species tied at a score enter the ranked list at the same threshold.
    ranked = sorted(
        ((float(row[column]), int(row["target"])) for row in predictions),
        key=lambda pair: pair[0],
        reverse=True,
    )
    require(all(isfinite(score) and y in (0, 1) for score, y in ranked), column)
    total_migrants = sum(y for _, y in ranked)
    require(total_migrants > 0, "Average precision needs at least one migrant.")
    seen = migrants = 0
    ap = 0.0
    for _, tied in groupby(ranked, key=lambda pair: pair[0]):
        labels = [y for _, y in tied]
        found = sum(labels)
        seen += len(labels)
        migrants += found
        ap += (found / total_migrants) * (migrants / seen)
    return ap


def main():
    split = read_rows("data/species-split.csv")
    predictions = read_rows("results/test-predictions.csv")
    results = read_rows("results/final-results.csv")
    require({r["split"] for r in split} == {"development", "reserved test"}, "Unknown split.")
    require(len(split) == len({r["Species1"] for r in split}) == 9004, "Species mismatch.")
    dev_genera = {r["genus"] for r in split if r["split"] == "development"}
    test_pairs = [(r["Species1"], r["genus"]) for r in split if r["split"] == "reserved test"]
    test_genera = {genus for _, genus in test_pairs}
    require(dev_genera.isdisjoint(test_genera), "A genus occurs on both sides.")
    require(len(test_genera) == 422 and len(test_pairs) == 1809, "Test split mismatch.")
    require(
        [(r["Species1"], r["genus"]) for r in predictions] == test_pairs,
        "Prediction rows do not match the reserved species and their order.",
    )
    require(sum(int(r["target"]) for r in predictions) == 258, "Test label count mismatch.")
    expected = {"Constant"} | {
        f"{model} / {inputs}"
        for model in ("Logistic regression", "Random forest")
        for inputs in ("Wing only", "All eight")
    }
    checked = set()
    for row in results:
        model = row["Algorithm"]
        column = "Constant" if model == "Constant" else f"{model} / {row['Inputs']}"
        ap = average_precision(predictions, column)
        require(isclose(ap, float(row["Test AP"]), rel_tol=0, abs_tol=1e-12), column)
        checked.add(column)
        print(f"{column:<31} {ap:.3f}")
    require(checked == expected and len(results) == 5, "Incomplete model comparison.")
    print("Verified 1,809 test species, 422 unseen genera and all five AP values.")


if __name__ == "__main__":
    main()
