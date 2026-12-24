import json
import csv
from pathlib import Path
from collections import defaultdict

BASE = Path(__file__).parent
INPUT = BASE / "processed" / "indian_clauses_classified.json"
OUTPUT = BASE / "processed" / "indian_manual_review.csv"

data = json.loads(INPUT.read_text(encoding="utf-8"))

by_document = defaultdict(list)
for clause in data:
    by_document[clause["document"]].append(clause)

rows = []

for document, clauses in by_document.items():
    clauses.sort(key=lambda x: x["clause_number"])

    # Select three clauses spread across each document.
    indices = sorted(set([
        0,
        len(clauses) // 2,
        len(clauses) - 1
    ]))

    for index in indices:
        clause = clauses[index]
        rows.append({
            "document": document,
            "clause_heading": clause["clause_heading"],
            "clause_text": clause["clause_text"],
            "predicted_category": clause["predicted_category"],
            "verified_category": ""
        })

with open(OUTPUT, "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

print("Manual review sample created:", len(rows))
print("Output:", OUTPUT)