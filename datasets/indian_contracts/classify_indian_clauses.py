from pathlib import Path
import json
import joblib

BASE_DIR = Path(__file__).parent
PROJECT_DIR = BASE_DIR.parent.parent

INPUT_FILE = BASE_DIR / "processed" / "indian_clauses_cleaned.json"
OUTPUT_FILE = BASE_DIR / "processed" / "indian_clauses_classified.json"
MODEL_FILE = PROJECT_DIR / "models" / "cuad_clause_classifier.joblib"

with open(INPUT_FILE, "r", encoding="utf-8") as file:
    clauses = json.load(file)

model = joblib.load(MODEL_FILE)

results = []

for clause in clauses:
    text = clause["clause_text"].strip()

    if not text:
        continue

    predicted_category = model.predict([text])[0]

    result = dict(clause)
    result["predicted_category"] = str(predicted_category)

    if hasattr(model, "predict_proba"):
        probabilities = model.predict_proba([text])[0]
        result["model_score"] = round(float(max(probabilities)), 4)

    results.append(result)

with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
    json.dump(results, file, ensure_ascii=False, indent=2)

print("Classification completed!")
print("Clauses classified:", len(results))
print("Output:", OUTPUT_FILE)