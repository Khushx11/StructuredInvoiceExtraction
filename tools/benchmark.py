"""Measure extraction and automation policy on template-disjoint invoice cohorts."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from invoice_review.documents import load_pages
from invoice_review.extract import MODELS, extract
from invoice_review.schema import HEADER, ITEM
from invoice_review.policy import THRESHOLDS, operating_point, select_threshold
from .review_replay import replay
from .scoring import assess, summarise
from .synthetic import generate


def validate_real_documents(root, manifest):
    """Check annotation shape and prevent byte-identical input across cohorts."""
    root = root.resolve()
    originals = {}
    for truth in manifest:
        identifier = truth["id"]
        if not isinstance(truth["header"], dict) or set(truth["header"]) != set(HEADER):
            raise ValueError(f"Incomplete header annotation for {identifier}")
        items = truth["line_items"]
        if not isinstance(items, list) or any(not isinstance(item, dict) or set(item) != set(ITEM) for item in items):
            raise ValueError(f"Incomplete line-item annotation for {identifier}")
        path = (root / truth["path"]).resolve()
        if not path.is_relative_to(root):
            raise ValueError(f"Document must be under the manifest directory: {identifier}")
        with path.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        if digest in originals:
            raise ValueError(f"Duplicate document bytes: {originals[digest]} and {identifier}")
        originals[digest] = identifier


def evaluate(root, manifest, *, review_replay=False):
    groups = {split: {row["template"] for row in manifest if row["split"] == split}
              for split in ("dev", "test", "stress")}
    if not groups["dev"] or not groups["test"] or groups["dev"] & (groups["test"] | groups["stress"]):
        raise ValueError("Development templates must be disjoint from evaluation templates.")
    if len({item["id"] for item in manifest}) != len(manifest):
        raise ValueError("Repeated document IDs.")
    records = {method: {split: [] for split in groups} for method in MODELS}
    known_kinds = {row["kind"] for row in manifest}
    if known_kinds not in ({"synthetic"}, {"real"}):
        raise ValueError("Run real and synthetic documents separately.")
    if known_kinds == {"real"}:
        validate_real_documents(root, manifest)
    replays = {method: [] for method in MODELS}
    engines = set()
    revisions = {method: set() for method in MODELS}
    for truth in manifest:
        with TemporaryDirectory() as temp:
            started = perf_counter()
            pages = load_pages(root / truth["path"], Path(temp))
            elapsed = perf_counter() - started
            engines.update(page.engine for page in pages)
            for method in MODELS:
                started = perf_counter()
                result = extract(pages, method)
                revisions[method].add(result["model"])
                elapsed_method = elapsed + perf_counter() - started
                records[method][truth["split"]].append(assess(result, truth, elapsed_method))
                if review_replay and truth["split"] == "test":
                    replays[method].append(replay(result, truth))
    methods = {}
    for method, batches in records.items():
        threshold = select_threshold(batches["dev"])
        all_points = {split: [operating_point(rows, t) for t in THRESHOLDS]
                      for split, rows in batches.items() if rows}
        methods[method] = {"model": MODELS[method], "observed_model_revisions": sorted(revisions[method]),
                           "selected_threshold": threshold,
                           "metrics": {split: summarise(rows) for split, rows in batches.items() if rows},
                           "operating_points": {split: next(p for p in points if p["threshold"] == threshold)
                                                for split, points in all_points.items()},
                           "coverage_error_curve": all_points}
        if review_replay:
            runs = replays[method]
            actions = Counter()
            for run in runs:
                actions.update(run["actions"])
            methods[method]["reference_guided_test_review"] = {
                "records": len(runs),
                "actions": dict(actions),
                "correct_after_review": sum(run["correct"] for run in runs),
                "original_preserved": sum(run["original_preserved"] for run in runs),
                "csv_matches_approved": sum(run["csv_matches_approved"] for run in runs),
                "approvals_with_flags": sum(run["approval_with_flags"] for run in runs),
            }
    return {"kind": next(iter(known_kinds)), "ocr_engines": sorted(engines),
            "cohort_templates": {key: sorted(values) for key, values in groups.items()}, "methods": methods}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, help="Permission-cleared external manifest, with local relative paths")
    parser.add_argument("--output", type=Path, default=Path("results/synthetic.json"))
    parser.add_argument("--per-template", type=int, default=4)
    parser.add_argument("--review-replay", action="store_true", help="Replay reference-guided test edits")
    args = parser.parse_args()
    if args.manifest:
        report = evaluate(args.manifest.parent, json.loads(args.manifest.read_text()),
                          review_replay=args.review_replay)
    else:
        with TemporaryDirectory() as temp:
            root = Path(temp)
            report = evaluate(root, generate(root, args.per_template), review_replay=args.review_replay)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print(f"Measured {report['kind']} results in {args.output}")


if __name__ == "__main__":
    main()

