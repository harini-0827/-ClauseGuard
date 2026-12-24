
import json
import os

DATASET_PATH = "datasets/cuad/extracted/CUADv1.json"
MAPPING_PATH = "datasets/cuad/category_mapping.json"

OUTPUT_PATH = "datasets/cuad/processed/cuad_clauses.json"
METADATA_PATH = "datasets/cuad/processed/cuad_metadata.json"


def extract_cuad_clauses():

    print("Loading CUAD dataset...")

    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        dataset = json.load(file)

    with open(MAPPING_PATH, "r", encoding="utf-8") as file:
        category_mapping = json.load(file)

    legal_clauses = []
    metadata_records = []
    skipped_categories = set()

    for article in dataset.get("data", []):

        article_title = article.get("title", "Unknown")

        for paragraph in article.get("paragraphs", []):

            for question in paragraph.get("qas", []):

                raw_question = question.get("question", "")

                if '"' not in raw_question:
                    continue

                cuad_category = raw_question.split('"')[1].strip()

                mapping = category_mapping.get(cuad_category, {})

                clauseguard_category = mapping.get(
                    "clauseguard_category", ""
                )

                classification_type = mapping.get(
                    "classification_type", ""
                )

                if not classification_type:
                    skipped_categories.add(cuad_category)
                    continue

                answers = question.get("answers", [])

                for answer in answers:

                    text = answer.get("text", "").strip()

                    if not text:
                        continue

                    record = {
                        "document": article_title,
                        "cuad_category": cuad_category,
                        "clauseguard_category": clauseguard_category,
                        "clause_text": text,
                        "answer_start": answer.get("answer_start"),
                        "source": "CUAD"
                    }

                    if classification_type == "legal_clause":
                        legal_clauses.append(record)

                    elif classification_type == "metadata":
                        metadata_records.append(record)

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)

    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(legal_clauses, file, indent=4, ensure_ascii=False)

    with open(METADATA_PATH, "w", encoding="utf-8") as file:
        json.dump(metadata_records, file, indent=4, ensure_ascii=False)

    print("\nCUAD extraction completed!")
    print(f"Legal clauses: {len(legal_clauses)}")
    print(f"Metadata records: {len(metadata_records)}")
    print(f"Skipped unmapped categories: {len(skipped_categories)}")
    print(f"Legal output: {OUTPUT_PATH}")
    print(f"Metadata output: {METADATA_PATH}")


if __name__ == "__main__":
    extract_cuad_clauses()
