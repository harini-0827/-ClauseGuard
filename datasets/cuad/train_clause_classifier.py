
import json
import random
from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, classification_report
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_FILE = BASE_DIR / "datasets" / "cuad" / "processed" / "cuad_clauses.json"
MODEL_DIR = BASE_DIR / "models"
MODEL_FILE = MODEL_DIR / "cuad_clause_classifier.joblib"

print("Loading CUAD clauses...")

with open(DATA_FILE, "r", encoding="utf-8") as file:
    records = json.load(file)

# Remove empty records and exact duplicate text/category pairs.
unique_records = {}
for record in records:
    text = record.get("clause_text", "").strip()
    category = record.get("clauseguard_category", "").strip()
    document = record.get("document", "").strip()

    if text and category and document:
        unique_records[(text, category)] = {
            "text": text,
            "category": category,
            "document": document,
        }

records = list(unique_records.values())

X = [r["text"] for r in records]
y = [r["category"] for r in records]
groups = [r["document"] for r in records]

print("Usable unique clauses:", len(records))
print("Categories:", len(set(y)))
print("Documents:", len(set(groups)))

# Split by document to prevent document-level data leakage.
splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.20,
    random_state=42,
)

train_indices, test_indices = next(
    splitter.split(X, y, groups)
)

X_train = [X[i] for i in train_indices]
X_test = [X[i] for i in test_indices]
y_train = [y[i] for i in train_indices]
y_test = [y[i] for i in test_indices]

print("Training clauses:", len(X_train))
print("Testing clauses:", len(X_test))

pipeline = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(
            ngram_range=(1, 2),
            max_features=50000,
            min_df=1,
            stop_words="english",
        ),
    ),
    (
        "classifier",
        LogisticRegression(
            max_iter=1000,
            class_weight="balanced",
        ),
    ),
])

print("\nTraining classifier...")
pipeline.fit(X_train, y_train)

predictions = pipeline.predict(X_test)

accuracy = accuracy_score(y_test, predictions)
macro_f1 = f1_score(
    y_test,
    predictions,
    average="macro",
    zero_division=0,
)

print("\n========== ACTUAL EVALUATION RESULTS ==========")
print(f"Accuracy: {accuracy:.4f}")
print(f"Macro F1: {macro_f1:.4f}")

print("\nClassification Report:")
print(classification_report(
    y_test,
    predictions,
    zero_division=0,
))

MODEL_DIR.mkdir(parents=True, exist_ok=True)
joblib.dump(pipeline, MODEL_FILE)

print("\nClassifier saved successfully:")
print(MODEL_FILE)
