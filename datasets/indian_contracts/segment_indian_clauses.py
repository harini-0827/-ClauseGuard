
from pathlib import Path
import json
import re

BASE = Path(__file__).parent
INPUT = BASE / "processed" / "indian_contracts.json"
OUTPUT = BASE / "processed" / "indian_clauses_cleaned.json"

documents = json.loads(INPUT.read_text(encoding="utf-8"))

NUMBERED = re.compile(
    r"^\s*(?:CLAUSE\s+)?"
    r"\(?\d+(?:\.\d+)*[.)]?\s+.+$",
    re.IGNORECASE
)

ARTICLE = re.compile(
    r"^\s*(?:ARTICLE|SECTION)\s+(?:[IVXLCDM]+|\d+)\b",
    re.IGNORECASE
)

KNOWN_HEADINGS = {
    "BACKGROUND",
    "PURPOSE",
    "CONFIDENTIALITY",
    "TERM",
    "TERM AND TERMINATION",
    "TERMINATION",
    "DEFINITIONS",
    "DISPUTE RESOLUTION",
    "GOVERNING LAW",
    "GOVERNING LAW AND JURISDICTION",
    "INTELLECTUAL PROPERTY",
    "REPRESENTATIONS AND WARRANTIES",
    "INDEMNITY",
    "LIMITATION OF LIABILITY",
    "MISCELLANEOUS",
    "NOTICES",
    "PUBLICATIONS",
    "TITLE AND PROPRIETARY RIGHTS",
    "RETURN OF CONFIDENTIAL INFORMATION",
    "REMEDIES",
    "ENTIRE AGREEMENT, AMENDMENT AND ASSIGNMENT",
    "IN WITNESS WHEREOF",
    "WITNESSES",
}

def segment(text):
    lines = [
        re.sub(r"\s+", " ", line).strip()
        for line in text.replace("\r", "\n").splitlines()
    ]
    lines = [line for line in lines if line]

    groups = []
    heading = "Opening provisions"
    content = []

    for line in lines:
        upper = line.upper().strip(" .:")
        is_known_heading = upper in KNOWN_HEADINGS
        is_numbered = bool(NUMBERED.match(line))
        is_article = bool(ARTICLE.match(line))

        if is_known_heading or is_numbered or is_article:
            if content:
                groups.append((heading, " ".join(content)))

            heading = line
            content = [line]
        else:
            content.append(line)

    if content:
        groups.append((heading, " ".join(content)))

    # Remove short standalone fragments and page-number-only segments.
    return [
        (heading, body)
        for heading, body in groups
        if len(body.strip()) >= 40
        and not re.fullmatch(r"\d+", body.strip())
    ]


results = []

for doc in documents:
    clauses = segment(doc.get("text", ""))

    print(f"{doc['document']}: {len(clauses)} segments")

    for i, (heading, body) in enumerate(clauses, start=1):
        results.append({
            "document": doc["document"],
            "clause_id": f"{Path(doc['document']).stem}_C{i}",
            "clause_number": i,
            "clause_heading": heading,
            "clause_text": body,
            "source": doc.get("source", "Indian contract samples"),
        })

OUTPUT.write_text(
    json.dumps(results, ensure_ascii=False, indent=2),
    encoding="utf-8",
)

print("\nClean segmentation completed.")
print("Documents:", len(documents))
print("Total segments:", len(results))
print("Output:", OUTPUT)
