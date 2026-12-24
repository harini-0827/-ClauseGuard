
import json
from pathlib import Path

dataset_path = Path("datasets/cuad/extracted/CUADv1.json")
output_path = Path("datasets/cuad/category_mapping.json")

with open(dataset_path, "r", encoding="utf-8") as file:
    dataset = json.load(file)

# Extract all CUAD category names.
# Extract all CUAD category names.
category_names = set()

for document in dataset.get("data", []):

    for paragraph in document.get("paragraphs", []):

        for question in paragraph.get("qas", []):

            raw_question = question.get(
                "question",
                question.get("raw_question", "")
            )

            if '"' in raw_question:
                category = raw_question.split('"')[1].strip()

                if category:
                    category_names.add(category)

print(f"CUAD categories: {len(category_names)}")

# Map only categories with existing detection support.
clauseguard_mappings = {
    "Uncapped Liability": "Uncapped Liability"
}

categories = {
    category: {
        "clauseguard_category": clauseguard_mappings.get(category, ""),
        "evaluation_status": (
            "mapped" if category in clauseguard_mappings
            else "not_mapped"
        )
    }
    for category in sorted(category_names)
}

output_path.parent.mkdir(parents=True, exist_ok=True)

with open(output_path, "w", encoding="utf-8") as file:
    json.dump(categories, file, indent=4)

print("CUAD categories:", len(categories))
print("Mapping template created:", output_path)

relevant_categories = {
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

print("\nRelevant CUAD categories:")

for category in categories:
    if category.casefold() in {
        item.casefold() for item in relevant_categories
    }:
        print("-", category)

selected_categories = [
    category for category in categories
    if category.casefold() in {
        item.casefold() for item in relevant_categories
    }
]

print("\nSelected:", len(selected_categories))
