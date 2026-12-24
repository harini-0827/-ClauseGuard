import ollama
import json
import time

from main import analyze_contract_with_ai

DATASET_PATH = "datasets/cuad/extracted/CUADv1.json"

with open(DATASET_PATH, "r", encoding="utf-8") as file:
    dataset = json.load(file)

for document in dataset["data"]:
    for paragraph in document.get("paragraphs", []):
        for question in paragraph.get("qas", []):

            if (
                "Uncapped Liability" in question.get("question", "")
                and question.get("answers")
            ):
                contract_text = paragraph.get("context", "")

                for answer in question["answers"]:
                    start = answer["answer_start"]
                    end = start + len(answer["text"])

                    print("\n--- CUAD EXPECTED ANSWER ---")
                    print(contract_text[max(0, start - 300):min(len(contract_text), end + 300)])

                section_start = contract_text.find("9. LIMITATION OF LIABILITY")
                section_end = contract_text.find("11. GENERAL", section_start)

                if section_start == -1 or section_end == -1:
                   raise ValueError("Could not locate liability section boundaries.")

                contract_text = contract_text[section_start:section_end]

                print("Document:", document["title"])
                print("Contract words:", len(contract_text.split()))
                print("Expected answer spans:", len(question["answers"]))
                for index, answer in enumerate(question["answers"], 1):
                  print(f"\nCUAD Answer {index}:")
                  print(answer["text"])

                start = time.perf_counter()

                response = ollama.chat(
    model="llama3.2:3b",
    messages=[
        {
            "role": "system",
            "content": """
You are a legal contract clause extraction assistant.

Identify all passages relevant to CUAD's Uncapped Liability category.

Include:
- General liability caps.
- Exceptions to liability caps.
- Uncapped indemnification obligations.
- Liability exclusions and carve-outs.

Rules:
1. Copy actual text from the supplied contract.
2. Do not invent or rewrite contract wording.
3. Do not assume a liability cap means unlimited liability.
4. Preserve which party is responsible for each obligation.
5. Return all relevant passages, not just keyword matches.
6. Return valid JSON only.

Required structure:
{
    "detected_clauses": [
        {
            "clause": "Exact contract passage"
        }
    ]
}
"""
        },
        {
            "role": "user",
            "content": contract_text
        }
    ],
    format="json",
    options={"temperature": 0.1, "num_predict": 1500}
)

                results = json.loads(response.message.content).get("detected_clauses", [])

                elapsed = time.perf_counter() - start

                print("\nAI analysis completed.")
                print("Processing time:", round(elapsed, 2), "seconds")
                print("Detected clauses:", len(results))

                for index, clause in enumerate(results, 1):
                    print(f"\nClause {index}:")
                    print(clause.get("clause", "")[:500])
                    print("Risk:", clause.get("risk_level"))

                break
        else:
            continue
        break
    else:
        continue
    break
