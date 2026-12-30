import json
import re
import time
from pathlib import Path
from collections import defaultdict

import ollama


# ---------------- CONFIGURATION ----------------

INPUT_FILE = Path("datasets/cuad/cuad_evaluation.json")
OUTPUT_FILE = Path("datasets/cuad/cuad_predictions_v2.json")
RESULT_FILE = Path("datasets/cuad/cuad_metrics_v2.json")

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
    MAX_CHUNK_SIZE = CHUNK_SIZE
    OVERLAP = CHUNK_OVERLAP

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
You are a precise legal contract clause extraction system.

TASK:
Identify and extract exact text belonging to the 14 specified
contract categories.

CATEGORIES AND STRICT DEFINITIONS:

1. Governing Law:
Extract text specifying which country's, state's, or jurisdiction's
laws govern interpretation of the agreement.
Do not classify jurisdiction or venue alone unless governing law
is explicitly addressed.

2. Non-Compete:
Restrictions preventing a party from engaging in competing
business activities during or after the agreement.

3. Exclusivity:
Terms requiring a party to deal exclusively with another party
or prohibiting dealings with competing providers or customers.
Do not classify ordinary preferred-vendor arrangements.

4. No-Solicit Of Customers:
Restrictions preventing solicitation, diversion, or interference
with the other party's customers or clients.
Do not classify general confidentiality obligations.

5. No-Solicit Of Employees:
Restrictions preventing recruitment, solicitation, or hiring
of the other party's employees or personnel.

6. Non-Disparagement:
Restrictions preventing negative, derogatory, or damaging
statements about another party.

7. Termination For Convenience:
A right to terminate the agreement without needing to prove
breach, default, or another specified cause.
Do not classify termination solely for breach or insolvency.

8. Renewal Term:
Terms specifying automatic renewal, extension, or the duration
of a renewed agreement.
Do not classify an initial contract duration alone.

9. Notice Period To Terminate Renewal:
The required advance notice or deadline for preventing
automatic renewal or terminating a renewal term.
Do not classify unrelated notice periods.

10. Anti-Assignment:
Restrictions or conditions governing transfer or assignment
of contractual rights or obligations.
Do not classify ordinary subcontracting provisions unless
assignment is explicitly addressed.

11. Audit Rights:
An express right to inspect, examine, or audit another party's
books, accounts, records, or relevant business documents.

12. Uncapped Liability:
Express liability exceptions or obligations that are excluded
from an otherwise applicable contractual liability cap.
Do not classify a general indemnity as uncapped liability
unless the text establishes that it is outside the cap.

13. Cap On Liability:
Terms establishing a maximum limit on a party's liability,
including monetary limits or formulas.
Do not classify general indemnity obligations as a liability cap.

14. Liquidated Damages:
Extract only a clause that establishes a specific, predetermined
monetary amount or objectively calculable formula payable as
compensation for a defined breach, delay, or failure to perform.

STRICT REQUIREMENTS:
- The payment must be expressly linked to a specific breach,
  delay, or failure.
- The amount or calculation formula must be stated in the contract.
- Extract the actual operative payment clause, not merely a
  reference to liquidated damages elsewhere.
- Do not classify ordinary interest, late-payment interest,
  service fees, royalties, indemnities, reimbursement,
  termination payments, or general damages exclusions.
- Do not classify clauses merely mentioning the words
  "damages", "penalty", or "liquidated damages".
- If the requirements are not satisfied, return [].

OUTPUT:
Return only the required JSON structure.
All 14 category keys must be present.
Each value must be an array of exact contract text strings.
Do not include markdown or explanations.

CONTRACT TEXT:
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

                            normalized_value = normalize(value)

                            is_duplicate = any(
                                normalized_value == normalize(existing)
                                or normalized_value in normalize(existing)
                                or normalize(existing) in normalized_value
                                for existing in combined[category]
                        )

                        if not is_duplicate:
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

# ---------------- CLAUSE-LEVEL MATCHING ----------------

MATCH_THRESHOLD = 0.50


def match_clauses(predicted, gold, threshold=MATCH_THRESHOLD):
    """
    Match predicted clauses to gold clauses.
    Each prediction and gold clause can be matched only once.
    """

    candidate_pairs = []

    for pred_index, prediction in enumerate(predicted):
        for gold_index, actual in enumerate(gold):

            score = token_f1(prediction, actual)

            if score >= threshold:
                candidate_pairs.append(
                    (score, pred_index, gold_index)
                )

    # Highest-scoring matches are considered first.
    candidate_pairs.sort(reverse=True)

    matched_predictions = set()
    matched_gold = set()
    matched_scores = []

    for score, pred_index, gold_index in candidate_pairs:

        if pred_index in matched_predictions:
            continue

        if gold_index in matched_gold:
            continue

        matched_predictions.add(pred_index)
        matched_gold.add(gold_index)
        matched_scores.append(score)

    return {
        "matched_count": len(matched_scores),
        "prediction_count": len(predicted),
        "gold_count": len(gold),
        "matched_token_f1": matched_scores
    }



print("\nCalculating evaluation metrics...")

metrics = {}
clause_category_metrics = {}

total_tp = 0
total_fp = 0
total_fn = 0

clause_total_tp = 0
clause_total_fp = 0
clause_total_fn = 0

all_matched_token_f1 = []

for category in RELEVANT_CATEGORIES:

    # -------- CATEGORY PRESENCE METRICS --------

    tp = 0
    fp = 0
    fn = 0
    extraction_scores = []

    # -------- CLAUSE-LEVEL METRICS --------

    clause_tp = 0
    clause_fp = 0
    clause_fn = 0
    matched_token_scores = []

    for contract_name, data in contracts.items():

        gold = data["gold"].get(category, [])

        predicted = predictions.get(
            contract_name, {}
        ).get(category, [])

        has_gold = bool(gold)
        has_prediction = bool(predicted)

        # Category presence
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

        # One-to-one clause matching
        matching = match_clauses(predicted, gold)

        matched = matching["matched_count"]

        clause_tp += matched
        clause_fp += matching["prediction_count"] - matched
        clause_fn += matching["gold_count"] - matched

        matched_token_scores.extend(
            matching["matched_token_f1"]
        )

    # Category presence scores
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

    # Clause-level scores
    clause_precision = (
        clause_tp / (clause_tp + clause_fp)
        if clause_tp + clause_fp else 0
    )

    clause_recall = (
        clause_tp / (clause_tp + clause_fn)
        if clause_tp + clause_fn else 0
    )

    clause_f1 = (
        2 * clause_precision * clause_recall /
        (clause_precision + clause_recall)
        if clause_precision + clause_recall else 0
    )

    clause_category_metrics[category] = {
        "true_positives": clause_tp,
        "false_positives": clause_fp,
        "false_negatives": clause_fn,
        "precision": round(clause_precision, 4),
        "recall": round(clause_recall, 4),
        "f1_score": round(clause_f1, 4),
        "mean_matched_token_f1": round(
            sum(matched_token_scores) /
            len(matched_token_scores), 4
        ) if matched_token_scores else 0
    }

    # Overall totals
    total_tp += tp
    total_fp += fp
    total_fn += fn

    clause_total_tp += clause_tp
    clause_total_fp += clause_fp
    clause_total_fn += clause_fn

    all_matched_token_f1.extend(matched_token_scores)


# -------- OVERALL CATEGORY METRICS --------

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


# -------- OVERALL CLAUSE METRICS --------

overall_clause_precision = (
    clause_total_tp / (clause_total_tp + clause_total_fp)
    if clause_total_tp + clause_total_fp else 0
)

overall_clause_recall = (
    clause_total_tp / (clause_total_tp + clause_total_fn)
    if clause_total_tp + clause_total_fn else 0
)

overall_clause_f1 = (
    2 * overall_clause_precision * overall_clause_recall /
    (overall_clause_precision + overall_clause_recall)
    if overall_clause_precision + overall_clause_recall else 0
)

mean_matched_token_f1 = (
    sum(all_matched_token_f1) / len(all_matched_token_f1)
    if all_matched_token_f1 else 0
)

results = {
    "dataset": "CUAD Test Split",
    "model": MODEL,
    "contracts_evaluated": len(contracts),
    "categories_evaluated": len(RELEVANT_CATEGORIES),
    "evaluation_type": "Category presence and clause-level extraction",

    "category_presence": {
        "true_positives": total_tp,
        "false_positives": total_fp,
        "false_negatives": total_fn,
        "precision": round(overall_precision, 4),
        "recall": round(overall_recall, 4),
        "f1_score": round(overall_f1, 4),
        "category_results": metrics
    },

    "clause_level": {
        "matching_method": "Greedy one-to-one token F1 matching",
        "matching_threshold": MATCH_THRESHOLD,
        "true_positives": clause_total_tp,
        "false_positives": clause_total_fp,
        "false_negatives": clause_total_fn,
        "precision": round(overall_clause_precision, 4),
        "recall": round(overall_clause_recall, 4),
        "f1_score": round(overall_clause_f1, 4),
        "mean_matched_token_f1": round(mean_matched_token_f1, 4),
        "category_results": clause_category_metrics
    }
}
# Save evaluation metrics
with open(RESULT_FILE, "w", encoding="utf-8") as f:
    json.dump(results, f, indent=4)

print("\nCUAD V2 evaluation completed!")
print(f"Category Presence F1: {overall_f1:.4f}")
print(f"Clause-Level F1: {overall_clause_f1:.4f}")
print(f"Metrics saved to: {RESULT_FILE}")