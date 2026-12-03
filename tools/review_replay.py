"""Measure reference-guided corrections through the production review API."""
from collections import Counter
import csv
from io import StringIO
import json

from invoice_review.export import export
from invoice_review.review import change, start
from invoice_review.schema import HEADER, ITEM, get_field
from .scoring import assess, canonical, flatten, signature


def replay(extraction, truth):
    """Keep exact rows, replace unmatched rows, then verify both exports."""
    record = start(extraction, 1.01, filename=truth["id"], digest=None,
                   pages=[], auto_approval=False)
    counts = Counter()

    def apply(operation, **details):
        nonlocal record
        record = change(record, {"operation": operation, **details})
        counts[operation] += 1

    def correct(path, value):
        key = path.rsplit(".", 1)[1]
        current = get_field(record["current"], path)["value"]
        if canonical(key, current) != canonical(key, value):
            apply("correct", path=path, value=None if value is None else str(value))

    for key in HEADER:
        correct(f"header.{key}", truth["header"][key])

    _, predicted = flatten(record["current"])
    remaining = Counter(map(signature, truth["line_items"]))
    for index in reversed(range(len(predicted))):
        row = signature(predicted[index])
        if remaining[row]:
            remaining[row] -= 1
        else:
            apply("remove_row", index=index)

    for item in truth["line_items"]:
        row = signature(item)
        if remaining[row]:
            remaining[row] -= 1
            index = len(record["current"]["line_items"])
            apply("add_row")
            for key in ITEM:
                correct(f"line_items.{index}.{key}", item[key])

    apply("approve", note="Reference-guided benchmark replay; residual flags recorded.")
    approved = json.loads(export(record, "json"))
    csv_rows = list(csv.DictReader(StringIO(export(record, "csv"))))
    _, current_rows = flatten(approved["current"])
    expected_csv = [
        {key: str(value) if value is not None else "" for key, value in item.items()}
        for item in current_rows
    ]
    for row in expected_csv:
        if row["description"].lstrip().startswith(("=", "+", "-", "@")):
            row["description"] = "'" + row["description"]
    return {"actions": dict(counts),
            "correct": assess(approved["current"], truth, 0)["correct"],
            "original_preserved": approved["original"] == extraction,
            "csv_matches_approved": [{key: row[key] for key in ITEM} for row in csv_rows] == expected_csv,
            "approval_with_flags": bool(approved["history"][-1]["remaining_flags"])}
