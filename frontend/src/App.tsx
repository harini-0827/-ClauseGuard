import { useState, type ChangeEvent, type DragEvent } from 'react'
import './App.css'
import DocumentHistory from "./DocumentHistory";
import DocumentComparison from "./DocumentComparison";
import MissingClauseDetection from "./MissingClauseDetection";
import ConflictingClauseDetection from "./ConflictingClauseDetection";
import ObligationsDetection from "./ObligationsDetection";
import HowItWorks from "./HowItWorks";
import PDFViewer from "./PDFViewer";

interface AnalysisResult {
  filename: string
  total_pages: number
  extracted_text: string
  word_count: number
    detected_clauses: {
    clause: string
    risk_level: string
        explanation: {
      why_flagged: string
      potential_impact: string
      recommendation: string
    }
    legal_references: {
      act_name: string
      section: string
      relevance: string
      verification_status?: string
      source_url?: string
    }[]
  }[]
  total_risks_detected: number
  risk_summary: {
    high: number
    medium: number
    low: number
  }
  status: string
}

function App() {
  const [isSidebarOpen, setIsSidebarOpen] = useState(false);
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [result, setResult] = useState<AnalysisResult | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [isDragging, setIsDragging] = useState(false)
  const [chatMessage, setChatMessage] = useState("");
  const [chatHistory, setChatHistory] = useState<
  { role: "user" | "assistant"; content: string }[]
>([]);
  const [isChatLoading, setIsChatLoading] = useState(false);
  const [isGuardChatOpen, setIsGuardChatOpen] = useState(false);

  const selectFile = (file?: File) => {
    if (!file || loading) return

    if (
      file.type !== 'application/pdf' &&
      !(file.type === '' && file.name.toLowerCase().endsWith('.pdf'))
    ) {
      setSelectedFile(null)
      setResult(null)
      setError('Please select a valid PDF file.')
      return
    }

    setSelectedFile(file)
    setResult(null)
    setError('')
  }

  const handleFileChange = (event: ChangeEvent<HTMLInputElement>) => {
    selectFile(event.target.files?.[0])
    event.target.value = ''
  }

  const handleDrop = (event: DragEvent<HTMLLabelElement>) => {
    event.preventDefault()
    setIsDragging(false)

    if (event.dataTransfer.files.length > 1) {
      setError('Please drop one PDF at a time.')
      return
    }

    selectFile(event.dataTransfer.files[0])
  }


const handleUpload = async () => {
  if (!selectedFile) {
    setError('Please select a PDF file first.')
    return
  }

  // Validate empty file before uploading
  if (selectedFile.size === 0) {
    setError('Uploaded PDF is empty. Please select a valid PDF file.')
    return
  }

  if (!selectedFile.name.toLowerCase().endsWith('.pdf')) {
    setError('Please upload a PDF file.')
    return
  }

  setLoading(true)
  setError('')
  setResult(null)

  const formData = new FormData()
  formData.append('file', selectedFile)

  try {
    const response = await fetch(
      'http://127.0.0.1:8000/upload-pdf',
      {
        method: 'POST',
        body: formData,
      }
    )

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.detail || 'PDF upload failed.')
    }

    setResult(data)
  } catch (err) {
    setError(
      err instanceof Error
        ? err.message
        : 'Something went wrong.'
    )
  } finally {
    setLoading(false)
  }
}

const handleSendMessage = async () => {
  if (!chatMessage.trim() || isChatLoading) return;

  const userMessage = chatMessage.trim();

  const updatedHistory = [
    ...chatHistory,
    { role: "user" as const, content: userMessage }
  ];

  setChatHistory(updatedHistory);
  setChatMessage("");
  setIsChatLoading(true);

  try {
    const response = await fetch(
      "http://127.0.0.1:8000/guard-chat",
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          message: userMessage,
          contract_text: result?.extracted_text || "",
          analysis_context: result
            ? JSON.stringify({
                risk_summary: result.risk_summary,
                detected_clauses: result.detected_clauses
              })
            : "",
          history: chatHistory
        })
      }
    );

    if (!response.ok) {
      throw new Error("Guard AI could not respond.");
    }

    const data = await response.json();

    setChatHistory([
      ...updatedHistory,
      { role: "assistant", content: data.reply }
    ]);

  } catch (error) {
    console.error("Guard AI error:", error);
    setError("Unable to connect to Guard AI. Please try again.");
  } finally {
    setIsChatLoading(false);
  }
};

  const handleDownloadReport = async () => {
    if (!result) return;

    try {
      const response = await fetch(
        "http://127.0.0.1:8000/download-report",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify(result),
        }
      );

      if (!response.ok) {
        throw new Error("Report generation failed.");
      }

      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);

      const link = document.createElement("a");
      link.href = url;
      link.download = "ClauseGuard_Report.pdf";
      link.click();

      window.URL.revokeObjectURL(url);
    } catch (error) {
      console.error("Report download failed:", error);
      setError("Unable to download the analysis report.");
    }
  };
  return (
    <main className="dashboard">
      <button
  className={`mobile-menu-toggle ${isSidebarOpen ? "sidebar-active" : ""}`}
  onClick={() => setIsSidebarOpen(!isSidebarOpen)}
  aria-label="Toggle navigation menu"
>
  {isSidebarOpen ? "×" : "☰"}
</button>

<nav className={`dashboard-nav ${isSidebarOpen ? "sidebar-open" : ""}`}>

<div className="sidebar-brand">
  <div className="brand-top">
    <div className="brand-icon">⚖</div>
    <h2>ClauseGuard</h2>
  </div>
  <p>SMART CONTRACT INTELLIGENCE</p>
</div>

  <a href="#upload-section" onClick={() => setIsSidebarOpen(false)}>Upload</a>
<a href="#history-section" onClick={() => setIsSidebarOpen(false)}>History</a>
<a href="#comparison-section" onClick={() => setIsSidebarOpen(false)}>Comparison</a>
<a href="#missing-section" onClick={() => setIsSidebarOpen(false)}>Missing Clauses</a>
<a href="#conflict-section" onClick={() => setIsSidebarOpen(false)}>Conflicts</a>
<a href="#obligations-section" onClick={() => setIsSidebarOpen(false)}>Obligations</a>
<a
  href="#guard-chat-section"
  onClick={(event) => {
    event.preventDefault();
    setIsGuardChatOpen(true);
    setIsSidebarOpen(false);
  }}
>
  Chat with Guard
</a>
<a href="#how-it-works" onClick={() => setIsSidebarOpen(false)}>How It Works</a>
</nav>
{isSidebarOpen && (
  <div
    className="sidebar-overlay"
    onClick={() => setIsSidebarOpen(false)}
  />
)}


<header id="upload-section" className="header">
  <div className="hero-title-area">
    <div>
      <h1>ClauseGuard</h1>
      <p>AI-Powered Contract Risk Analysis</p>
    </div>

  </div>

  <label className="upload-button">
    + Upload Contract
    <input
      type="file"
      accept=".pdf,application/pdf"
      onChange={handleFileChange}
      disabled={loading}
      hidden
    />
  </label>
</header>


      <label
        className={`drop-zone${isDragging ? ' is-dragging' : ''}`}
        onDragOver={(event) => {
          event.preventDefault()
          if (!loading) setIsDragging(true)
        }}
        onDragLeave={(event) => {
          if (!event.currentTarget.contains(event.relatedTarget as Node | null)) {
            setIsDragging(false)
          }
        }}
        onDrop={handleDrop}
      >
        <input
          type="file"
          accept=".pdf,application/pdf"
          onChange={handleFileChange}
          disabled={loading}
          hidden
        />
        <svg
  className="pdf-icon"
  viewBox="0 0 64 64"
  width="64"
  height="64"
  aria-hidden="true"
>
  <path
    d="M16 6h22l12 12v40H16z"
    fill="#fff5f8"
    stroke="currentColor"
    strokeWidth="2.5"
    strokeLinejoin="round"
  />
  <path
    d="M38 6v12h12"
    fill="none"
    stroke="currentColor"
    strokeWidth="2.5"
    strokeLinejoin="round"
  />
  <rect x="9" y="29" width="38" height="18" rx="4" fill="currentColor" />
  <text
    x="28"
    y="42"
    textAnchor="middle"
    fontSize="11"
    fontWeight="700"
    fill="white"
  >
    PDF
  </text>
</svg>
        <strong>
          {isDragging ? 'Release to select your PDF' : 'Drag and drop a contract PDF here'}
        </strong>
        <span>or click to browse</span>
      </label>

      {selectedFile && (
  <section className="welcome selected-contract">
          <h2>Selected Contract</h2>
          <p>{selectedFile.name}</p>
          <button onClick={handleUpload} disabled={loading}>
            {loading && <span className="loading-spinner" aria-hidden="true" />}
  {loading ? 'Analyzing contract…' : 'Analyze Contract'}
          </button>
          {result && (
  <p className="analysis-status" role="status">
    Analysis complete. Use <strong>Upload Contract</strong> to choose another PDF.
  </p>
)}
{result && (
  <button
    className="download-report-button"
    onClick={handleDownloadReport}
  >
    Download Analysis Report
  </button>
)}
        </section>
      )}

      {error && (
        <section className="welcome" role="alert">
          <p style={{ color: 'red' }}>{error}</p>
        </section>
      )}

      <section className="stats">
        <div className="card">
          <h3>Total Documents</h3>
          <h2>{result ? 1 : 0}</h2>
        </div>

        <div className="card high">
          <h3>High-Risk Clauses</h3>
          <h2>{result?.risk_summary.high ?? 0}</h2>
        </div>

        <div className="card medium">
          <h3>Medium-Risk Clauses</h3>
          <h2>{result?.risk_summary.medium ?? 0}</h2>
        </div>

        <div className="card low">
          <h3>Low-Risk Clauses</h3>
          <h2>{result?.risk_summary.low ?? 0}</h2>
        </div>
      </section>

     {result && (
  <section className="welcome analysis-results">
    <h2>Analysis Results</h2>
    <div className="risk-distribution">
  <h3>Risk Distribution</h3>

  <div className="distribution-bar">
    {result.total_risks_detected > 0 && (
      <>
        <div
          className="distribution-high"
          style={{
            width: `${(result.risk_summary.high / result.total_risks_detected) * 100}%`
          }}
        />

        <div
          className="distribution-medium"
          style={{
            width: `${(result.risk_summary.medium / result.total_risks_detected) * 100}%`
          }}
        />

        <div
          className="distribution-low"
          style={{
            width: `${(result.risk_summary.low / result.total_risks_detected) * 100}%`
          }}
        />
      </>
    )}
  </div>

  <div className="distribution-legend">
    <span>🔴 High: {result.risk_summary.high}</span>
    <span>🟡 Medium: {result.risk_summary.medium}</span>
    <span>🟢 Low: {result.risk_summary.low}</span>
  </div>
</div>
    <div className={`analysis-summary ${
  result.risk_summary.high > 0
    ? 'summary-high'
    : result.total_risks_detected > 0
      ? 'summary-warning'
      : 'summary-success'
}`}>
  <h3>
    {result.risk_summary.high > 0
      ? 'High-Risk Clauses Identified'
      : result.total_risks_detected > 0
        ? 'Potential Risks Identified'
        : 'No Predefined Risks Detected'}
  </h3>

  <p>
    {result.risk_summary.high > 0
      ? `We identified ${result.risk_summary.high} high-risk clause(s). Review them carefully before proceeding.`
      : result.total_risks_detected > 0
        ? `We identified ${result.total_risks_detected} potential risk(s). Review the detected clauses carefully.`
        : 'No predefined risk keywords were detected in this document.'}
  </p>
</div>

    <div className="result-details">
  <h3>Document Overview</h3>

  <div className="document-overview">
    <div className="overview-card">
      <span>Document Name</span>
      <strong>{result.filename}</strong>
    </div>

    <div className="overview-card">
      <span>Total Pages</span>
      <strong>{result.total_pages}</strong>
    </div>

    <div className="overview-card">
      <span>Word Count</span>
      <strong>{result.word_count.toLocaleString()}</strong>
    </div>

    <div className="overview-card">
      <span>Risks Detected</span>
      <strong>{result.total_risks_detected}</strong>
    </div>
  </div>
</div>

    <div className="result-section">
  <h3>Detected Risk Clauses</h3>

  {result.detected_clauses.length > 0 ? (
    result.detected_clauses.map((clause, index) => (
      <div
        key={index}
        className={`risk-clause risk-${clause.risk_level.toLowerCase()}`}
      >
        <span className="risk-badge">
          {clause.risk_level.toUpperCase()} RISK
        </span>

        <p><strong>Clause:</strong> {clause.clause}</p>

        <div className="clause-explanation">
          <div>
            <h4>Why Was This Flagged?</h4>
            <p>{clause.explanation.why_flagged}</p>
          </div>

          <div>
            <h4>Potential Impact</h4>
            <p>{clause.explanation.potential_impact}</p>
          </div>

          <div>
            <h4>Recommendation</h4>
            <p>{clause.explanation.recommendation}</p>
          </div>
        </div>
        <div className="legal-references">
  <h4>⚖️ Legal References & Applicable Laws</h4>
  {(clause.legal_references ?? []).length > 0 ? (
    clause.legal_references.map((reference, refIndex) => (
      <div className="legal-reference-card" key={refIndex}>
        <p>
          <strong>Applicable Law:</strong> {reference.act_name}
        </p>

        <p>
          <strong>Section:</strong> {reference.section}
        </p>

        <p>
          <strong>Why Relevant:</strong> {reference.relevance}
        </p>

        <p className="legal-verification">
          ⚠️ {reference.verification_status || "Requires legal verification"}
        </p>

        <a
          href={reference.source_url || "https://www.indiacode.nic.in/"}
          target="_blank"
          rel="noopener noreferrer"
        >
          View Official India Code ↗
        </a>
      </div>
    ))
  ) : (
    <p>No verified legal reference identified. Legal verification required.</p>
  )}
</div>

      </div>
    ))
  ) : (
    <p>No predefined risk keywords detected.</p>
  )}
</div>

    <div className="result-section">
      <h3>Extracted Contract Text</h3>
      <pre className="contract-text">
        {result.extracted_text}
      </pre>
    </div>
  </section>
)}

     {!result && !selectedFile && !error && (
        <section className="welcome">
          <h2>Welcome to ClauseGuard</h2>
          <p>
            Upload a contract PDF to identify potential risks
            and understand important clauses.
          </p>
        </section>
      )}
      {selectedFile &&
  selectedFile.size > 0 &&
  selectedFile.name.toLowerCase().endsWith('.pdf') && (
  <PDFViewer
    file={selectedFile}
    clauses={result?.detected_clauses || []}
  />
)}
            <section
  id="history-section"
  style={{ scrollMarginTop: "30px" }}
>
  <DocumentHistory />
</section>

<DocumentComparison />
<MissingClauseDetection />
<ConflictingClauseDetection />
<ObligationsDetection />
<div id="how-it-works" style={{ scrollMarginTop: "30px" }}>
  <HowItWorks />
</div>

<footer className="legal-disclaimer">
  <div className="disclaimer-icon">⚖️</div>

  <div>

    <h3>Important Legal Disclaimer</h3>

    <p>
      ClauseGuard provides automated contract analysis for
      informational purposes only. The detected risks,
      explanations, and recommendations are not legal advice
      and should not be considered a substitute for consultation
      with a qualified legal professional.
    </p>

    <p>
      Always review your agreement carefully and seek
      professional legal advice before making important
      contractual decisions.
    </p>
  </div>
</footer>

<button
  className="guard-chat-launcher cute-robot-launcher"
  onClick={() => setIsGuardChatOpen(!isGuardChatOpen)}
  aria-label="Open Guard AI chat"
  title="Chat with Guard AI"
>
  <span className="cute-robot">
    <span className="robot-antenna">
      <span />
    </span>
    <span className="robot-head">
      <span className="robot-ear left" />
      <span className="robot-ear right" />
      <span className="robot-eyes">
        <i />
        <i />
      </span>
      <span className="robot-smile" />
      <span className="robot-cheek left" />
      <span className="robot-cheek right" />
    </span>
    <span className="robot-body">
      <span className="robot-heart">♥</span>
    </span>
    <span className="robot-arm left" />
    <span className="robot-arm right" />
    <span className="robot-leg left" />
    <span className="robot-leg right" />
  </span>
</button>

{isGuardChatOpen && (
  <section id="guard-chat-section" className="guard-chat-section guard-chat-floating">

<div className="guard-chat-header">
  <div>
    <h2>✨ Chat with Guard AI</h2>
    <p>Your intelligent contract analysis assistant</p>
  </div>

  <div className="guard-chat-header-actions">
    <span className="guard-status">● AI Assistant</span>

    <button
      className="guard-chat-close"
      onClick={() => setIsGuardChatOpen(false)}
      aria-label="Close Guard AI"
      title="Close chat"
    >
      ×
    </button>
  </div>
</div>


  <div className="guard-chat-messages">
    {chatHistory.length === 0 && (
      <div className="guard-chat-welcome">
        <h3>Hello! I'm Guard AI.</h3>
        <p>
          Ask me about contract clauses, detected risks,
          recommendations, or Indian legal provisions.
        </p>
      </div>
    )}

    {chatHistory.map((message, index) => (
      <div
        key={index}
        className={`guard-message ${message.role}`}
      >
        <strong>
          {message.role === "user" ? "You" : "Guard AI"}
        </strong>
        <p>{message.content}</p>
      </div>
    ))}

    {isChatLoading && (
  <div className="guard-message assistant typing-indicator">
    <span></span>
    <span></span>
    <span></span>
    <small>Guard AI is thinking</small>
  </div>
)}
  </div>

  <form
    className="guard-chat-input"
    onSubmit={(event) => {
      event.preventDefault();
      handleSendMessage();
    }}
  >
    <input
      type="text"
      value={chatMessage}
      onChange={(event) => setChatMessage(event.target.value)}
      placeholder="Ask Guard AI about your contract..."
      disabled={isChatLoading}
    />

    <button
      type="submit"
      disabled={!chatMessage.trim() || isChatLoading}
    >
      {isChatLoading ? "Thinking..." : "Send"}
    </button>
  </form>

  {!result && (
    <p className="guard-chat-note">
      Upload a contract to enable contract-specific answers.
    </p>
  )}
  </section>
)}

    </main>
  )
}

export default App
