import ollama
import os
import json
import time
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from fastapi.responses import StreamingResponse
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from pypdf import PdfReader
from io import BytesIO
from fastapi.middleware.cors import CORSMiddleware
import sqlite3
from datetime import datetime
import difflib
from pydantic import BaseModel
import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database connection
def get_db_connection():
    connection = sqlite3.connect("clauseguard.db")
    connection.row_factory = sqlite3.Row
    return connection


# Create documents table
def init_db():
    connection = get_db_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            upload_date TEXT NOT NULL,
            total_pages INTEGER,
            word_count INTEGER,
            total_risks_detected INTEGER,
            high_risks INTEGER,
            medium_risks INTEGER,
            low_risks INTEGER,
            extracted_text TEXT,
            analysis_data TEXT
        )
    """)

    connection.commit()
    connection.close()


init_db()
# Document comparison request model
class ComparisonRequest(BaseModel):
    original_text: str
    modified_text: str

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
# Clause explanation system

def explain_risk(keyword: str):

    explanations = {
        "unlimited liability": {
            "why_flagged": "This clause may expose a party to unlimited financial responsibility.",
            "potential_impact": "You could face significant financial losses if a dispute or claim occurs.",
            "recommendation": "Consider negotiating a reasonable liability cap."
        },

        "without notice": {
            "why_flagged": "This wording may allow an action to take place without prior notification.",
            "potential_impact": "You might not receive sufficient time to respond or prepare.",
            "recommendation": "Review whether advance written notice should be required."
        },

        "terminate at any time": {
            "why_flagged": "This wording may allow a party to terminate the agreement at any time.",
            "potential_impact": "You could lose access to services or contractual benefits unexpectedly.",
            "recommendation": "Consider negotiating reasonable termination conditions and notice periods."
        },

        "automatic renewal": {
            "why_flagged": "This clause may automatically extend the agreement.",
            "potential_impact": "You could remain bound by the agreement for another term if you miss the cancellation deadline.",
            "recommendation": "Check the renewal period and cancellation deadline."
        },

        "penalty": {
            "why_flagged": "This clause mentions a financial penalty.",
            "potential_impact": "You may have to pay additional charges if certain contractual conditions are not met.",
            "recommendation": "Review how the penalty is calculated and when it applies."
        },

        "non-refundable": {
            "why_flagged": "This wording may restrict your ability to receive a refund.",
            "potential_impact": "You might lose money even if you cancel or discontinue the agreement.",
            "recommendation": "Check whether any exceptions or refund conditions are available."
        },

        "written notice": {
            "why_flagged": "This clause requires communication through written notice.",
            "potential_impact": "You may need to follow specific written communication procedures to exercise your contractual rights.",
            "recommendation": "Check the required notice format, delivery method, and deadline."
        },

        "confidential information": {
            "why_flagged": "This clause concerns the protection of confidential information.",
            "potential_impact": "You may have obligations to protect certain information from unauthorized disclosure.",
            "recommendation": "Review what information is confidential and how long the obligation continues."
        }
    }

    return explanations.get(keyword, {
        "why_flagged": "This clause matched a predefined risk keyword.",
        "potential_impact": "Its actual impact depends on the surrounding contractual language.",
        "recommendation": "Review the complete clause before accepting the agreement."
    })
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
                    "risk_level": risk_level,
                    "explanation": explain_risk(keyword)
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
# Free local AI-powered contract analysis
def analyze_contract_with_ai(contract_text: str):
    def analyze_contract_with_ai(contract_text: str):

      print("AI ANALYSIS STARTED")

    start_time = time.perf_counter()

    start_time = time.perf_counter()

    response = ollama.chat(
        model="llama3.2:3b",
        messages=[
            {
                "role": "system",
                "content": """
                Analyze the contract and return valid JSON only.

                Use this structure:
                {
                    "detected_clauses": [
                        {
                            "clause": "Actual clause text",
                            "risk_level": "high",
                            "explanation": {
                               "why_flagged": "Brief reason in one sentence",
                               "potential_impact": "Brief impact in one sentence",
                               "recommendation": "One practical recommendation"
}
                    ]
                }

                Risk levels: high, medium, low.
                Do not invent contract clauses.
                If no risks are found, return an empty list.
                This is informational analysis, not legal advice.
                """
            },
            {
                "role": "user",
                "content": contract_text
            }
        ],
        format="json",
        options={
            "temperature": 0.1,
            "num_predict": 700
},
keep_alive="10m"
    )
    print("OLLAMA RESPONSE RECEIVED")
    end_time = time.perf_counter()
    print(f"AI Analysis Time: {end_time - start_time:.2f} seconds")
    

    result = json.loads(response.message.content)
    detected_clauses = result.get("detected_clauses", [])
    valid_levels = {"high", "medium", "low"}

    for item in detected_clauses:
         level = item.get("risk_level", "medium").lower()

         if level not in valid_levels:
             level = "medium"

         item["risk_level"] = level

    return detected_clauses

    

# POST API for PDF upload
# POST API for PDF upload
@app.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):

    try:
        # Step 1: Validate file extension
        if not file.filename or not file.filename.lower().endswith(".pdf"):
            raise HTTPException(
                status_code=400,
                detail="Please upload a PDF file."
            )

        # Step 2: Set maximum file size to 10 MB
        MAX_FILE_SIZE = 10 * 1024 * 1024

        # Step 3: Read maximum allowed size + 1 byte
        pdf_content = await file.read(MAX_FILE_SIZE + 1)

        # Step 4: Check file size
        if len(pdf_content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="PDF file is too large. Maximum allowed size is 10 MB."
            )

        # Step 5: Check whether file is empty
        if not pdf_content:
            raise HTTPException(
                status_code=400,
                detail="Uploaded PDF is empty."
            )
        # Validate actual PDF file content
        if not pdf_content.startswith(b"%PDF-"):
            raise HTTPException(
                status_code=400,
                detail="Invalid PDF file. Please upload a valid PDF."
            )

        # Step 6: Extract PDF text and analyze clauses
        try:
            pdf = PdfReader(BytesIO(pdf_content))

            extracted_text = ""

            for page in pdf.pages:
                extracted_text += page.extract_text() or ""

            try:
              detected_clauses = analyze_contract_with_ai(extracted_text)
              
            except Exception:
               logger.exception("Local AI analysis failed. Using keyword-based fallback.")
               detected_clauses = detect_risks(extracted_text)

            risk_summary = {
                "high": sum(
                    1 for clause in detected_clauses
                    if clause["risk_level"] == "high"
                ),
                "medium": sum(
                    1 for clause in detected_clauses
                    if clause["risk_level"] == "medium"
                ),
                "low": sum(
                    1 for clause in detected_clauses
                    if clause["risk_level"] == "low"
                )
            }
            # Save document analysis to database
                        # Save document analysis to database
            connection = get_db_connection()

            try:
                connection.execute("""
                    INSERT INTO documents (
                        filename,
                        upload_date,
                        total_pages,
                        word_count,
                        total_risks_detected,
                        high_risks,
                        medium_risks,
                        low_risks,
                        extracted_text,
                        analysis_data
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    file.filename,
                    datetime.now().isoformat(),
                    len(pdf.pages),
                    len(extracted_text.split()),
                    len(detected_clauses),
                    risk_summary["high"],
                    risk_summary["medium"],
                    risk_summary["low"],
                    extracted_text,
                    json.dumps(detected_clauses)
                ))

                connection.commit()

            finally:
                connection.close()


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

        except Exception as e:
            logger.exception("PDF processing failed")
            print("ACTUAL ERROR:", repr(e))

            raise HTTPException(
             status_code=400,
             detail="Unable to read or process this PDF file."
            )

    finally:
        # Step 7: Always close the uploaded file
        await file.close()

# GET API for document history
@app.get("/documents")
def get_documents():

    connection = get_db_connection()

    try:
        documents = connection.execute("""
            SELECT
                id,
                filename,
                upload_date,
                total_pages,
                word_count,
                total_risks_detected,
                high_risks,
                medium_risks,
                low_risks
            FROM documents
            ORDER BY id DESC
        """).fetchall()

        return {
            "total_documents": len(documents),
            "documents": [dict(document) for document in documents]
        }

    finally:
        connection.close()
# GET API for individual document details
@app.get("/documents/{document_id}")
def get_document_details(document_id: int):

    connection = get_db_connection()

    try:
        document = connection.execute(
            "SELECT * FROM documents WHERE id = ?",
            (document_id,)
        ).fetchone()

        if document is None:
            raise HTTPException(
                status_code=404,
                detail="Document not found."
            )

        result = dict(document)
        result["analysis_data"] = json.loads(
            result["analysis_data"]
        )

        return result

    finally:
        connection.close()
# DELETE API for document history
@app.delete("/documents/{document_id}")
def delete_document(document_id: int):

    connection = get_db_connection()

    try:
        cursor = connection.execute(
            "DELETE FROM documents WHERE id = ?",
            (document_id,)
        )

        connection.commit()

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Document not found."
            )

        return {
            "message": "Document deleted successfully."
        }

    finally:
        connection.close()
# POST API for document comparison
@app.post("/compare-documents")
def compare_documents(request: ComparisonRequest):

    original_lines = request.original_text.splitlines()
    modified_lines = request.modified_text.splitlines()

    matcher = difflib.SequenceMatcher(
        None,
        original_lines,
        modified_lines
    )

    added = []
    removed = []
    modified = []

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():

        if tag == "insert":
            added.extend(modified_lines[j1:j2])

        elif tag == "delete":
            removed.extend(original_lines[i1:i2])

        elif tag == "replace":
            modified.append({
                "original": original_lines[i1:i2],
                "updated": modified_lines[j1:j2]
            })
      # Analyze risks in both contract versions
    original_risks = detect_risks(request.original_text)
    modified_risks = detect_risks(request.modified_text)

    original_risk_summary = {
        "high": sum(1 for r in original_risks if r["risk_level"] == "high"),
        "medium": sum(1 for r in original_risks if r["risk_level"] == "medium"),
        "low": sum(1 for r in original_risks if r["risk_level"] == "low")
    }

    modified_risk_summary = {
        "high": sum(1 for r in modified_risks if r["risk_level"] == "high"),
        "medium": sum(1 for r in modified_risks if r["risk_level"] == "medium"),
        "low": sum(1 for r in modified_risks if r["risk_level"] == "low")
    }          

    return {
        "added_clauses": added,
        "removed_clauses": removed,
        "modified_clauses": modified,
        "total_changes": len(added) + len(removed) + len(modified),
        "original_risk_summary": original_risk_summary,
        "modified_risk_summary": modified_risk_summary
    }
# POST API for missing clause detection
@app.post("/detect-missing-clauses")
def detect_missing_clauses(request: ComparisonRequest):

    required_clauses = {
        "Confidentiality": ["confidentiality", "confidential information"],
        "Termination": ["termination", "terminate"],
        "Payment Terms": ["payment", "invoice"],
        "Dispute Resolution": ["dispute resolution", "arbitration"],
        "Governing Law": ["governing law", "jurisdiction"],
        "Liability": ["liability", "liable"],
        "Intellectual Property": ["intellectual property", "copyright"],
        "Force Majeure": ["force majeure", "unforeseen circumstances"]
    }

    contract_text = request.original_text.lower()

    missing_clauses = []

    for clause_name, keywords in required_clauses.items():

        if not any(keyword in contract_text for keyword in keywords):
            missing_clauses.append(clause_name)

    return {
        "missing_clauses": missing_clauses,
        "total_missing_clauses": len(missing_clauses)
    }
# POST API for conflicting clause detection
@app.post("/detect-conflicting-clauses")
def detect_conflicting_clauses(request: ComparisonRequest):

    conflict_pairs = [
        {
            "clause_1": "Payment must be made within 30 days.",
            "clause_2": "Payment must be made within 60 days.",
            "keywords_1": ["30 days"],
            "keywords_2": ["60 days"]
        },
        {
            "clause_1": "The agreement can be terminated immediately.",
            "clause_2": "The agreement requires 30 days notice before termination.",
            "keywords_1": ["immediately"],
            "keywords_2": ["30 days notice"]
        },
        {
            "clause_1": "Confidential information may be shared freely.",
            "clause_2": "Confidential information must not be disclosed.",
            "keywords_1": ["shared freely"],
            "keywords_2": ["must not be disclosed"]
        }
    ]

    contract_text = request.original_text.lower()

    detected_conflicts = []

    for pair in conflict_pairs:

        has_first = any(
            keyword in contract_text
            for keyword in pair["keywords_1"]
        )

        has_second = any(
            keyword in contract_text
            for keyword in pair["keywords_2"]
        )

        if has_first and has_second:
            detected_conflicts.append({
                "clause_1": pair["clause_1"],
                "clause_2": pair["clause_2"]
            })

    return {
        "conflicting_clauses": detected_conflicts,
        "total_conflicts": len(detected_conflicts)
    }
# POST API for obligations and deadlines detection
@app.post("/detect-obligations")
def detect_obligations(request: ComparisonRequest):

    import re

    contract_text = request.original_text

    patterns = [
        r".{0,100}(?:must|shall|required to|obligated to).{0,150}",
        r".{0,100}(?:within \d+ days|within \d+ months|within \d+ years).{0,150}",
        r".{0,100}(?:deadline|due date|notice period).{0,150}"
    ]

    obligations = []

    for pattern in patterns:
        matches = re.findall(pattern, contract_text, re.IGNORECASE)

        for match in matches:
            cleaned_match = " ".join(match.split())

            if cleaned_match not in obligations:
                obligations.append(cleaned_match)

    return {
        "obligations": obligations,
        "total_obligations": len(obligations)
    }
# POST API for downloadable analysis report
@app.post("/download-report")
def download_report(report_data: dict):

    from html import escape
    from datetime import datetime

    buffer = BytesIO()

    pdf = SimpleDocTemplate(
        buffer,
        pagesize=A4
    )

    styles = getSampleStyleSheet()
    content = []

    content.append(
        Paragraph("ClauseGuard - Contract Analysis Report", styles["Title"])
    )

    content.append(Spacer(1, 20))

    content.append(
        Paragraph(
            f"Filename: {escape(str(report_data.get('filename', 'Unknown')))}",
            styles["Normal"]
        )
    )

    content.append(
        Paragraph(
            f"Generated: {datetime.now().strftime('%d-%m-%Y %H:%M')}",
            styles["Normal"]
        )
    )

    content.append(Spacer(1, 20))

    content.append(Paragraph("Risk Summary", styles["Heading2"]))

    summary = report_data.get("risk_summary", {})

    for level in ["high", "medium", "low"]:
        content.append(
            Paragraph(
                f"{level.title()} Risks: {summary.get(level, 0)}",
                styles["Normal"]
            )
        )

    content.append(Spacer(1, 20))

    content.append(Paragraph("Detected Risk Clauses", styles["Heading2"]))

    for index, clause in enumerate(
        report_data.get("detected_clauses", []), 1
    ):
        content.append(
            Paragraph(f"{index}. {escape(str(clause.get('clause', '')))}",
                      styles["Heading3"])
        )

        content.append(
            Paragraph(
                f"Risk Level: {escape(str(clause.get('risk_level', 'Unknown')))}",
                styles["Normal"]
            )
        )

        explanation = clause.get("explanation", {})

        for key, label in [
            ("why_flagged", "Why Flagged"),
            ("potential_impact", "Potential Impact"),
            ("recommendation", "Recommendation")
        ]:
            content.append(
                Paragraph(
                    f"<b>{label}:</b> {escape(str(explanation.get(key, 'Not available')))}",
                    styles["Normal"]
                )
            )

        content.append(Spacer(1, 12))

    pdf.build(content)

    buffer.seek(0)

    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={
            "Content-Disposition": 'attachment; filename="ClauseGuard_Report.pdf"'
        }
    )