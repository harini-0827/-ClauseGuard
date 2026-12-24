import json
from pathlib import Path
from collections import Counter

DATASET_PATH = Path("datasets/cuad/extracted/CUADv1.json")


def load_cuad_dataset():
    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        dataset = json.load(file)

    contracts = []

    for article in dataset["data"]:
        for paragraph in article["paragraphs"]:
            contracts.append({
                "title": article["title"],
                "context": paragraph["context"],
                "annotations": paragraph["qas"]
            })

    return contracts


def analyze_categories(contracts):
    category_counts = Counter()
    positive_counts = Counter()
    negative_counts = Counter()

    for contract in contracts:
        for question in contract["annotations"]:
            category = question["question"].split("Details:")[0]

            category_counts[category] += 1

            if question["answers"]:
                positive_counts[category] += 1
            else:
                negative_counts[category] += 1

    print("\nCUAD CATEGORY ANALYSIS")
    print("----------------------")
    print("Unique categories:", len(category_counts))

    for category, total in category_counts.items():
        print("\nCategory:", category)
        print("Total examples:", total)
        print("Positive:", positive_counts[category])
        print("Negative:", negative_counts[category])


if __name__ == "__main__":
    contracts = load_cuad_dataset()

    print("Total contracts:", len(contracts))

    analyze_categories(contracts)