
from pathlib import Path
import json

from pypdf import PdfReader
from docx import Document

BASE_DIR = Path(__file__).parent
RAW_DIR = BASE_DIR / "raw"
OUTPUT_DIR = BASE_DIR / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

results = []

for file_path in RAW_DIR.iterdir():
    if not file_path.is_file():
        continue

    try:
        if file_path.suffix.lower() == ".pdf":
            reader = PdfReader(str(file_path))
            text = "\n".join(
                page.extract_text() or "" for page in reader.pages
            )
        elif file_path.suffix.lower() == ".docx":
            document = Document(str(file_path))
            text = "\n".join(
                paragraph.text for paragraph in document.paragraphs
            )
        else:
            continue

        results.append({
            "document": file_path.name,
            "format": file_path.suffix.lower(),
            "text": text.strip(),
            "character_count": len(text.strip()),
            "source": "Startup India / Indian contract samples"
        })

        print(f"Extracted: {file_path.name}")

    except Exception as error:
        print(f"Failed: {file_path.name} - {error}")

output_file = OUTPUT_DIR / "indian_contracts.json"

with open(output_file, "w", encoding="utf-8") as file:
    json.dump(results, file, ensure_ascii=False, indent=2)

print("\nExtraction completed!")
print(f"Documents processed: {len(results)}")
print(f"Output: {output_file}")
