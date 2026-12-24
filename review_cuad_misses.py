from run_cuad_benchmark import get_chunks
import json
from pathlib import Path

folder = Path("datasets/cuad")
records = json.loads((folder / "cuad_evaluation.json").read_text(encoding="utf-8"))
predictions = json.loads((folder / "cuad_predictions.json").read_text(encoding="utf-8"))

category = "Cap On Liability"
misses = []

for record in records:
    if record["category"] != category or not record["answers"]:
        continue

    contract = record["contract"]
    if contract not in predictions:
        continue

    if not predictions[contract].get(category):
        misses.append(contract)

print("Missed contracts:", len(misses))

for contract in misses[:3]:
    print("\nCONTRACT:", contract)
    for record in records:
        if record["contract"] == contract and record["category"] == category:
            for answer in record["answers"]:
                print("CUAD clause:", answer["text"])

contract = misses[0]

for label, clauses in predictions[contract].items():
    for clause in clauses:
        if "liabil" in clause.lower():
            print(f"\n{label}:\n{clause}")

import json

with open("datasets/cuad/cuad_evaluation.json", encoding="utf-8") as f:
    data = json.load(f)

print("Data type:", type(data).__name__)

if isinstance(data, dict):
    print("Top-level keys:", list(data.keys()))
elif isinstance(data, list) and data:
    print("First record type:", type(data[0]).__name__)
    if isinstance(data[0], dict):
        print("First record keys:", list(data[0].keys()))

with open("datasets/cuad/cuad_evaluation.json", encoding="utf-8") as f:
    records = json.load(f)

for record in records:
    if (
        record["contract"].startswith("CENTRACKINTERNATIONALINC_10_29_1999")
        and record["category"] == "Cap On Liability"
    ):
        context = record.get("context") or ""
        phrase = "one (1) month's fees"
        position = context.lower().find(phrase)

        print("Phrase start index:", position)

        if position >= 0:
            print("Approximate chunk number:", position // 900 + 1)
            print("Nearby text:", context[max(0, position - 150):position + 150])
        break
    print("\n========== EXACT CHUNK INSPECTION ==========")

contract = "CENTRACKINTERNATIONALINC_10_29_1999-EX-10.3-WEB SITE HOSTING AGREEMENT"

record = next(
    r for r in records
    if r["contract"] == contract
    and r["category"] == "Cap On Liability"
)

chunks = get_chunks(record["context"])

for i, chunk in enumerate(chunks, 1):
    if "one (1) month" in chunk.lower() or "consequential damages" in chunk.lower():
        print(f"\nCHUNK: {i}/{len(chunks)}")
        print(chunk)