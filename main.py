from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from pypdf import PdfReader
from io import BytesIO
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="ClauseGuard API",
    description="AI-powered legal agreement analysis platform",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# GET API
@app.get("/")
def home():
    return {
        "message": "Welcome to ClauseGuard API!",
        "status": "Running successfully"
    }


# Agreement text structure
class AgreementText(BaseModel):
    text: str


# POST API for text analysis
@app.post("/analyze-text")
def analyze_text(agreement: AgreementText):

    text = agreement.text.strip()

    return {
        "message": "Agreement received successfully!",
        "word_count": len(text.split()),
        "character_count": len(text),
        "analysis_status": "Text received"
    }
# Basic clause detection

# Risk classification system


def detect_risks(text: str):

    text = text.lower()

    risk_categories = {
        "high": [
            "unlimited liability",
            "without notice",
            "terminate at any time"
        ],

        "medium": [
            "automatic renewal",
            "penalty",
            "non-refundable"
        ],

        "low": [
            "written notice",
            "confidential information"
        ]
    }

    detected_clauses = []

    for risk_level, keywords in risk_categories.items():

        for keyword in keywords:

            if keyword in text:

                detected_clauses.append({
                    "clause": keyword,
                    "risk_level": risk_level
                })

    return detected_clauses


@app.post("/analyze-clauses")
def analyze_clauses(agreement: AgreementText):

    detected_clauses = detect_risks(agreement.text)

    return {
        "message": "Clause analysis completed",
        "detected_clauses": detected_clauses,
        "total_risks_detected": len(detected_clauses)
    }


    


# POST API for PDF upload
@app.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF file."
        )

    pdf_content = await file.read()

    if not pdf_content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded PDF is empty."
        )

    try:
        pdf = PdfReader(BytesIO(pdf_content))

        extracted_text = ""

        for page in pdf.pages:
            extracted_text += page.extract_text() or ""

        detected_clauses = detect_risks(extracted_text)
        risk_summary = {
    "high": sum(1 for clause in detected_clauses if clause["risk_level"] == "high"),
    "medium": sum(1 for clause in detected_clauses if clause["risk_level"] == "medium"),
    "low": sum(1 for clause in detected_clauses if clause["risk_level"] == "low")
}
        return {
             "filename": file.filename,
    "total_pages": len(pdf.pages),
    "extracted_text": extracted_text,
    "word_count": len(extracted_text.split()),
    "detected_clauses": detected_clauses,
    "total_risks_detected": len(detected_clauses),
    "risk_summary": risk_summary,
    "status": "PDF processed successfully"
        }

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Unable to read this PDF file."
        )

    finally:
        await file.close()