import json
import re
import time
from pathlib import Path
from collections import defaultdict

import ollama


# ---------------- CONFIGURATION ----------------

INPUT_FILE = Path("datasets/cuad/cuad_evaluation.json")
OUTPUT_FILE = Path("datasets/cuad/cuad_predictions.json")
RESULT_FILE = Path("datasets/cuad/cuad_metrics.json")

MODEL = "llama3.2:3b"
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 100

RELEVANT_CATEGORIES = [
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
]


# ---------------- TEXT PROCESSING ----------------

def normalize(text):
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    return text.strip()



def get_chunks(text):
    MAX_CHUNK_SIZE = 1500
    OVERLAP = 200

    # Split text around paragraph boundaries.
    paragraphs = [
        p.strip()
        for p in text.split("\n")
        if p.strip()
    ]

    chunks = []
    current_chunk = ""

    for paragraph in paragraphs:

        # Handle paragraphs larger than the maximum size.
        if len(paragraph) > MAX_CHUNK_SIZE:
            if current_chunk:
                chunks.append(current_chunk)
                current_chunk = ""

            start = 0

            while start < len(paragraph):
                end = start + MAX_CHUNK_SIZE
                chunks.append(paragraph[start:end])

                if end >= len(paragraph):
                    break

                start = end - OVERLAP

            continue

        # Add paragraph if it fits.
        if len(current_chunk) + len(paragraph) + 1 <= MAX_CHUNK_SIZE:
            current_chunk += ("\n" if current_chunk else "") + paragraph

        else:
            if current_chunk:
                chunks.append(current_chunk)

            current_chunk = paragraph

    if current_chunk:
        chunks.append(current_chunk)

    return chunks



def token_f1(prediction, ground_truth):
    pred_tokens = normalize(prediction).split()
    gold_tokens = normalize(ground_truth).split()

    if not pred_tokens or not gold_tokens:
        return 0.0

    common = defaultdict(int)

    for token in gold_tokens:
        common[token] += 1

    matches = 0

    for token in pred_tokens:
        if common[token] > 0:
            matches += 1
            common[token] -= 1

    if matches == 0:
        return 0.0

    precision = matches / len(pred_tokens)
    recall = matches / len(gold_tokens)

    return 2 * precision * recall / (precision + recall)


OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "clauses": {
            "type": "object",
            "properties": {
                category: {
                    "type": "array",
                    "items": {"type": "string"}
                }
                for category in RELEVANT_CATEGORIES
            },
            "required": RELEVANT_CATEGORIES,
            "additionalProperties": False
        }
    },
    "required": ["clauses"],
    "additionalProperties": False
}

# ---------------- AI EXTRACTION ----------------


def extract_clauses(contract_chunk):

    prompt = f"""
Extract exact contract text for these 14 categories:
{json.dumps(RELEVANT_CATEGORIES)}

Return ONLY this JSON structure:
{{"clauses": {{
    "Governing Law": [],
    "Non-Compete": [],
    "Exclusivity": [],
    "No-Solicit Of Customers": [],
    "No-Solicit Of Employees": [],
    "Non-Disparagement": [],
    "Termination For Convenience": [],
    "Renewal Term": [],
    "Notice Period To Terminate Renewal": [],
    "Anti-Assignment": [],
    "Audit Rights": [],
    "Uncapped Liability": [],
    "Cap On Liability": [],
    "Liquidated Damages": []
}}}}

Rules:
- Copy exact contract wording only.
- Never invent or paraphrase.
- Use [] when no matching clause exists.
- Keep JSON compact and valid.
- No markdown or explanations.
- Assign text only to categories it explicitly matches.
- Do not classify general confidentiality or trademark clauses as Liquidated Damages.
- Liquidated Damages requires a specified payment or formula for a breach.
- If the match is uncertain, return [] for that category.

CONTRACT:
{contract_chunk}
"""

    for attempt in range(5):

        current_prompt = prompt

        if attempt > 0:
            current_prompt += """
IMPORTANT: Your previous response was invalid JSON.
Return a shorter, complete, valid JSON response.
Do not leave any string or array unfinished.
"""

        response = ollama.chat(
            model=MODEL,
            messages=[
                {"role": "user", "content": current_prompt}
            ],
            format=OUTPUT_SCHEMA,
            options={
                "temperature": 0,
                "num_predict": 4000
            },
            keep_alive="10m"
        )


        try:
            print("RAW RESPONSE:", repr(response.message.content[:1000]))
            print("RESPONSE LENGTH:", len(response.message.content))
            result = json.loads(response.message.content)
            clauses = result.get("clauses", {})

            if not isinstance(clauses, dict):
                raise ValueError("Invalid clauses structure")

            for category in RELEVANT_CATEGORIES:

                value = clauses.get(category, [])

                if value is None:
                    clauses[category] = []

                elif isinstance(value, str):
                    clauses[category] = (
                        [value] if value.strip() else []
                    )

                elif isinstance(value, list):
                    clauses[category] = [
                        item for item in value
                        if isinstance(item, str) and item.strip()
                    ]

                else:
                    raise ValueError(
                        f"Invalid data type for {category}: "
                        f"{type(value).__name__}"
                    )

            return clauses

        except (json.JSONDecodeError, ValueError) as error:
            print(f"JSON error: Attempt {attempt + 1}/5")
            print(error)
            time.sleep(2)


    raise RuntimeError(
        "Ollama failed to generate valid JSON after 5 attempts."
    )

# ---------------- LOAD CUAD DATA ----------------

print("Loading CUAD evaluation dataset...")

with open(INPUT_FILE, "r", encoding="utf-8") as file:
    records = json.load(file)


contracts = {}

for record in records:

    contract_name = record["contract"]

    if contract_name not in contracts:
        contracts[contract_name] = {
            "context": record["context"],
            "gold": defaultdict(list)
        }

    category = record["category"]

    for answer in record.get("answers", []):
        answer_text = answer.get("text", "").strip()

        if answer_text:
            contracts[contract_name]["gold"][category].append(
                answer_text
            )


print("Total contracts:", len(contracts))


# ---------------- RESUME PREVIOUS PROGRESS ----------------

if OUTPUT_FILE.exists():

    with open(OUTPUT_FILE, "r", encoding="utf-8") as file:
        predictions = json.load(file)

else:
    predictions = {}


# ---------------- RUN EVALUATION ----------------

for index, (contract_name, data) in enumerate(contracts.items(), 1):

    if contract_name in predictions:
        print(f"[{index}/{len(contracts)}] Already completed.")
        continue

    print(f"\n[{index}/{len(contracts)}] Processing:")
    print(contract_name)

    chunks = get_chunks(data["context"])

    combined = {
        category: []
        for category in RELEVANT_CATEGORIES
    }

    for chunk_number, chunk in enumerate(chunks, 1):

        print(
            f"  Processing chunk {chunk_number}/{len(chunks)}"
        )

        try:
            extracted = extract_clauses(chunk)

            for category in RELEVANT_CATEGORIES:

                values = extracted.get(category, [])

                if isinstance(values, str):
                    values = [values]

                if isinstance(values, list):

                    for value in values:

                        if isinstance(value, str) and value.strip():

                            if normalize(value) not in [
                                normalize(existing)
                                for existing in combined[category]
                            ]:
                                combined[category].append(value.strip())

        except Exception as error:

            print("  ERROR:", error)
            raise

    predictions[contract_name] = combined

    # Save after every completed contract
    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(
            predictions,
            file,
            indent=2,
            ensure_ascii=False
        )

    print("  Contract completed and saved.")

    time.sleep(1)


# ---------------- CALCULATE METRICS ----------------

print("\nCalculating evaluation metrics...")

metrics = {}

total_tp = 0
total_fp = 0
total_fn = 0

category_f1_scores = []

for category in RELEVANT_CATEGORIES:

    tp = 0
    fp = 0
    fn = 0

    extraction_scores = []

    for contract_name, data in contracts.items():

        gold = data["gold"].get(category, [])

        predicted = predictions.get(
            contract_name, {}
        ).get(category, [])

        has_gold = len(gold) > 0
        has_prediction = len(predicted) > 0

        if has_gold and has_prediction:
            tp += 1

            best_score = max(
                token_f1(pred, actual)
                for pred in predicted
                for actual in gold
            )

            extraction_scores.append(best_score)

        elif has_prediction and not has_gold:
            fp += 1

        elif has_gold and not has_prediction:
            fn += 1

    precision = tp / (tp + fp) if tp + fp else 0
    recall = tp / (tp + fn) if tp + fn else 0

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0
    )

    extraction_f1 = (
        sum(extraction_scores) / len(extraction_scores)
        if extraction_scores else 0
    )

    metrics[category] = {
        "true_positives": tp,
        "false_positives": fp,
        "false_negatives": fn,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1_score": round(f1, 4),
        "mean_extraction_token_f1": round(extraction_f1, 4)
    }

    total_tp += tp
    total_fp += fp
    total_fn += fn

    category_f1_scores.append(f1)


overall_precision = (
    total_tp / (total_tp + total_fp)
    if total_tp + total_fp else 0
)

overall_recall = (
    total_tp / (total_tp + total_fn)
    if total_tp + total_fn else 0
)

overall_f1 = (
    2 * overall_precision * overall_recall /
    (overall_precision + overall_recall)
    if overall_precision + overall_recall else 0
)

results = {
    "dataset": "CUAD Test Split",
    "model": MODEL,
    "contracts_evaluated": len(contracts),
    "categories_evaluated": len(RELEVANT_CATEGORIES),
    "evaluation_type": "Category presence detection and extraction",
    "overall": {
        "true_positives": total_tp,
        "false_positives": total_fp,
        "false_negatives": total_fn,
        "precision": round(overall_precision, 4),
        "recall": round(overall_recall, 4),
        "f1_score": round(overall_f1, 4)
    },
    "category_results": metrics
}


with open(RESULT_FILE, "w", encoding="utf-8") as file:
    json.dump(
        results,
        file,
        indent=2,
        ensure_ascii=False
    )


print("\n========== CUAD EVALUATION COMPLETE ==========")
print("Contracts:", len(contracts))
print("Categories:", len(RELEVANT_CATEGORIES))
print("Precision:", round(overall_precision, 4))
print("Recall:", round(overall_recall, 4))
print("F1 Score:", round(overall_f1, 4))

print("\nResults saved to:", RESULT_FILE)
