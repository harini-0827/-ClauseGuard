import json
from pathlib import Path

SOURCE = Path("datasets/cuad/extracted/test.json")
OUTPUT = Path("datasets/cuad/cuad_evaluation.json")

SELECTED = {
    "Governing Law",
    "Non-Compete",
    "Exclusivity",
    "No-Solicit Of Customers",
    "No-Solicit Of Employees",
    "Non-Disparagement",
    "Termination For Convenience",
    "Renewal Term",
    "Notice Period To Terminate Renewal",
    "Anti-Assignment",
    "Audit Rights",
    "Uncapped Liability",
    "Cap On Liability",
    "Liquidated Damages"
}

with open(SOURCE, encoding="utf-8") as file:
    dataset = json.load(file)

records = []

for article in dataset["data"]:
    for paragraph in article["paragraphs"]:
        for question in paragraph["qas"]:
            category = question["question"].split('"')[1]

            if category not in SELECTED:
                continue

            records.append({
                "contract": article["title"],
                "category": category,
                "context": paragraph["context"],
                "answers": question["answers"]
            })

with open(OUTPUT, "w", encoding="utf-8") as file:
    json.dump(records, file, indent=2)

print("Evaluation records:", len(records))
print("Output:", OUTPUT)