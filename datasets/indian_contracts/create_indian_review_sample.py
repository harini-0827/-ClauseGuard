
import json
import csv
import shutil
from pathlib import Path
from collections import defaultdict
from datetime import datetime

BASE = Path(__file__).parent
INPUT = BASE / "processed" / "indian_clauses_classified.json"
OUTPUT = BASE / "processed" / "indian_manual_review.csv"

data = json.loads(INPUT.read_text(encoding="utf-8"))

# Preserve existing reviews before generating a new sample.
previous_reviews = {}

if OUTPUT.exists():
    with open(OUTPUT, "r", newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)

        for row in reader:
            key = (
                row.get("document", ""),
                row.get("clause_heading", ""),
                row.get("clause_text", "")
            )
            previous_reviews[key] = row

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = OUTPUT.with_name(
        f"indian_manual_review_backup_{timestamp}.csv"
    )
    shutil.copy2(OUTPUT, backup)
    print("Previous review backed up:", backup.name)

by_document = defaultdict(list)

for clause in data:
    by_document[clause["document"]].append(clause)

rows = []

for document, clauses in by_document.items():
    clauses.sort(key=lambda x: x["clause_number"])

    indices = sorted(set([
        0,
        len(clauses) // 2,
        len(clauses) - 1
    ]))

    for index in indices:
        clause = clauses[index]

        key = (
            document,
            clause["clause_heading"],
            clause["clause_text"]
        )

        old = previous_reviews.get(key, {})

        rows.append({
            "document": document,
            "clause_heading": clause["clause_heading"],
            "clause_text": clause["clause_text"],
            "model_predicted_category": clause["predicted_category"],
            "independent_manual_label": (
                old.get("independent_manual_label")
                or old.get("verified_category")
                or ""
            ),
            "included_in_taxonomy_metrics": (
                old.get("included_in_taxonomy_metrics", "")
            )
        })

fieldnames = [
    "document",
    "clause_heading",
    "clause_text",
    "model_predicted_category",
    "independent_manual_label",
    "included_in_taxonomy_metrics"
]

with open(OUTPUT, "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)

print("Manual review sample created:", len(rows))
print("Output:", OUTPUT)
