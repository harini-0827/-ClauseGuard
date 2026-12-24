
import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]
FRAMEWORK_FILE = BASE_DIR / "indian_law" / "legal_framework.json"


def load_legal_framework():
    with open(FRAMEWORK_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def analyze_indian_clause(clause_text, clause_category):
    if not clause_text or not clause_text.strip():
        raise ValueError("Clause text cannot be empty.")

    if not clause_category or not clause_category.strip():
        raise ValueError("Clause category cannot be empty.")

    framework = load_legal_framework()
    relevant_rules = []

    category = clause_category.strip().lower()

    for act in framework.get("frameworks", []):
        for rule in act.get("rules", []):
            applicable_categories = [
                item.lower()
                for item in rule.get("clause_categories", [])
            ]

            if "all" in applicable_categories or category in applicable_categories:
                relevant_rules.append({
                    "act": act["act"],
                    "section": rule["section"],
                    "topic": rule["topic"],
                    "review_focus": rule["review_focus"],
                    "review_type": rule["review_type"],
                    "official_source": act.get("official_source")
                })

    return {
        "jurisdiction": framework.get("jurisdiction", "India"),
        "clause_category": clause_category,
        "clause_text": clause_text,
        "relevant_provisions": relevant_rules,
        "provisions_found": len(relevant_rules),
        "status": "Preliminary legal review required",
        "disclaimer": framework.get("disclaimer")
    }
