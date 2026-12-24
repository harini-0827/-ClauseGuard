# ⚖️ ClauseGuard
### AI-Powered Contract Risk Analysis Platform

ClauseGuard is an AI-powered contract analysis platform designed to help users understand legal documents, identify potentially risky clauses, and review important contractual obligations.

Upload a PDF contract and let ClauseGuard analyze its contents using local AI and rule-based detection.

## ✨ Features

- **PDF Upload & Text Extraction** – Upload PDF contracts and extract their text.
- **AI-Powered Risk Analysis** – Analyze contract clauses using a locally running Llama 3.2 model.
- **Risk Classification** – Identify High, Medium, and Low-risk clauses.
- **Clause Explanations** – Understand why a clause is flagged, its potential impact, and suggested recommendations.
- **PDF Viewer** – View uploaded documents alongside their analysis.
- **Document History** – Access previously analyzed contracts and their saved results.
- **Document Comparison** – Compare contract documents and identify textual differences.
- **Missing Clause Detection** – Identify potentially missing contractual provisions.
- **Conflicting Clause Detection** – Flag potentially conflicting provisions.
- **Obligations & Deadlines** – Identify important responsibilities and time-related commitments.
- **Downloadable Reports** – Generate PDF reports containing analysis results.
- **Guard AI Assistant** – Additional assistance for understanding contract-related information.

## 🛠️ Tech Stack

**Frontend**
- React
- TypeScript
- Vite
- CSS

**Backend**
- Python
- FastAPI
- SQLite
- PyPDF

**AI**
- Ollama
- Llama 3.2 (3B)

**Other Tools**
- Git & GitHub
- VS Code

## 🏗️ Project Structure

```text
ClauseGuard/
│
├── frontend/
│   ├── src/
│   │   ├── App.tsx
│   │   ├── App.css
│   │   ├── DocumentHistory.tsx
│   │   ├── DocumentComparison.tsx
│   │   ├── PDFViewer.tsx
│   │   └── ...
│   ├── package.json
│   └── ...
│
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

## 🚀 Installation & Setup

### Prerequisites

- Python 3.10+
- Node.js and npm
- Ollama

### 1. Clone the repository

```bash
git clone https://github.com/harini-0827/-ClauseGuard.git
cd -ClauseGuard
```

### 2. Set up the Python environment

```bash
python -m venv .venv
```

Activate the environment on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install backend dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Ollama and download the model

```bash
ollama pull llama3.2:3b
```

Ensure Ollama is running before analyzing documents.

### 5. Start the backend

From the project root:

```bash
python -m uvicorn main:app --reload
```

Backend API:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

### 6. Set up the frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend:

`http://localhost:5173`

## 🔄 Application Workflow

1. Upload a PDF contract.
2. Extract text from the uploaded document.
3. Analyze the contract using local AI and risk detection logic.
4. Classify potentially risky clauses.
5. Display explanations and recommendations.
6. Save analysis results in document history.
7. Review, compare, and download reports.

## 🔐 Privacy & Security

- Local AI processing through Ollama.
- PDF upload validation.
- File size restrictions.
- SQLite-based document history.

## ⚠️ Disclaimer

ClauseGuard is an educational and informational contract analysis tool. It does not provide legal advice or replace a qualified legal professional. Users should consult a lawyer before making legal decisions.

## 🔮 Future Improvements

- Improved legal-domain AI accuracy.
- Semantic contract comparison.
- Advanced authentication and authorization.
- PostgreSQL database integration.
- Automated testing and deployment.
- Multilingual contract analysis.

## 👩‍💻 Author

Developed as a B.Tech engineering portfolio project.

---

**ClauseGuard – Making Contract Analysis Smarter and Easier.**