
import json
import ollama

INPUT_FILE = "datasets/cuad/cuad_evaluation.json"
MODEL = "llama3.2:3b"

with open(INPUT_FILE, "r", encoding="utf-8") as file:
    records = json.load(file)

contract = next(
    record for record in records
    if record["contract"].startswith("CENTRACKINTERNATIONALINC")
)

text = contract["context"]

# Reproduce the benchmark's chunking logic.
paragraphs = [p.strip() for p in text.split("\n") if p.strip()]
chunks = []
current = ""

for paragraph in paragraphs:
    if len(paragraph) > 1500:
        if current:
            chunks.append(current)
            current = ""

        start = 0
        while start < len(paragraph):
            end = start + 1500
            chunks.append(paragraph[start:end])
            if end >= len(paragraph):
                break
            start = end - 200
    elif len(current) + len(paragraph) + 1 <= 1500:
        current += ("\n" if current else "") + paragraph
    else:
        if current:
            chunks.append(current)
        current = paragraph

if current:
    chunks.append(current)

target = next(
    (chunk for chunk in chunks if "i-on will not be liable" in chunk.lower()),
    None
)

if target is None:
    raise ValueError("Liability clause not found in chunks.")

categories = [
    "Governing Law", "Non-Compete", "Exclusivity",
    "No-Solicit Of Customers", "No-Solicit Of Employees",
    "Non-Disparagement", "Termination For Convenience",
    "Renewal Term", "Notice Period To Terminate Renewal",
    "Anti-Assignment", "Audit Rights", "Uncapped Liability",
    "Cap On Liability", "Liquidated Damages"
]

schema = {
    "type": "object",
    "properties": {
        "clauses": {
            "type": "object",
            "properties": {
                category: {
                    "type": "array",
                    "items": {"type": "string"}
                }
                for category in categories
            },
            "required": categories,
            "additionalProperties": False
        }
    },
    "required": ["clauses"],
    "additionalProperties": False
}

prompt = f"""
Extract exact contract text for these 14 categories:
{json.dumps(categories)}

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

CAP ON LIABILITY:
- Identify clauses that limit, cap, restrict, or establish the maximum financial liability of a party.
- Include monetary limits, aggregate liability limits, fee-based caps, and exclusions of consequential, indirect, incidental, or special damages.
- Include the complete relevant liability provision, not just the monetary amount.
- A clause stating that liability is limited to a specified amount or period of fees belongs here.

UNCAPPED LIABILITY:
- Identify provisions specifying liabilities or obligations that are excluded from an otherwise applicable liability cap.
- Include express exceptions to liability limitations.
- Do not classify an ordinary liability cap as uncapped liability.

LIQUIDATED DAMAGES:
- Identify specified damages payable upon a breach or failure to perform.
- Require an expressly stated payment amount or calculation formula for breach.
- A general liability cap, maximum liability amount, or fee-based liability limit is NOT liquidated damages.
- Do not classify a limitation of liability as liquidated damages merely because it mentions money.

OTHER CATEGORIES:
- Assign text only when it matches the relevant category.
- Do not classify general confidentiality or trademark clauses as Liquidated Damages.
- If uncertain, return [] for that category.


CONTRACT:
{target}
"""

print("Testing CENTRACK liability chunk...")
print("Chunk length:", len(target))

response = ollama.chat(
    model=MODEL,
    messages=[{"role": "user", "content": prompt}],
    format=schema,
    options={"temperature": 0, "num_predict": 4000},
    keep_alive="10m"
)

raw = response.message.content

print("\n========== RAW AI RESPONSE ==========")
print(raw)

result = json.loads(raw)
clauses = result["clauses"]

print("\n========== LIABILITY RESULTS ==========")
for category in ["Cap On Liability", "Uncapped Liability"]:
    print(f"\n{category}:")
    print(json.dumps(clauses[category], indent=2))

with open(
    "datasets/cuad/centrack_baseline_test.json",
    "w",
    encoding="utf-8"
) as file:
    json.dump(clauses, file, indent=2, ensure_ascii=False)

print("\nDiagnostic output saved separately.")
