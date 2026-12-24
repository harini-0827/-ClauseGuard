import json
from collections import defaultdict

with open("datasets/cuad/cuad_evaluation.json", encoding="utf-8") as f:
    data = json.load(f)

categories = defaultdict(lambda: {"positive": 0, "negative": 0})

for item in data:
    category = item["category"]

    if item["answers"]:
        categories[category]["positive"] += 1
    else:
        categories[category]["negative"] += 1

for category, counts in sorted(categories.items()):
    print(
        category,
        "| Positive:", counts["positive"],
        "| Negative:", counts["negative"]
    )