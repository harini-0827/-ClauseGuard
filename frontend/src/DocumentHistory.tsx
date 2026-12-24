import { useEffect, useState } from "react";

interface Document {
  id: number;
  filename: string;
  upload_date: string;
  total_pages: number;
  word_count: number;
  total_risks_detected: number;
  high_risks: number;
  medium_risks: number;
  low_risks: number;
}
interface DocumentDetails extends Document {
  extracted_text: string;
  analysis_data: {
  clause: string;
  risk_level: string;
  explanation: {
    why_flagged: string;
    potential_impact: string;
    recommendation: string;
  };
  legal_references?: {
    act_name: string;
    section: string;
    relevance: string;
    verification_status?: string;
    source_url?: string;
  }[];
}[];
}

function DocumentHistory() {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedDocument, setSelectedDocument] =
  useState<DocumentDetails | null>(null);

 useEffect(() => {
  const loadDocuments = async () => {
    try {
      const response = await fetch("http://127.0.0.1:8000/documents");

      if (!response.ok) {
        throw new Error("Failed to fetch documents");
      }

      const data = await response.json();
      setDocuments(data.documents || []);
    } catch (error) {
      console.error("History loading failed:", error);
    } finally {
      setLoading(false);
    }
  };

  loadDocuments();
}, []);
  const deleteDocument = async (id: number) => {
  const confirmed = window.confirm(
    "Are you sure you want to delete this document from history?"
  );

  if (!confirmed) return;

  try {
    const response = await fetch(
      `http://127.0.0.1:8000/documents/${id}`,
      {
        method: "DELETE",
      }
    );

    if (!response.ok) {
      throw new Error("Unable to delete document.");
    }

    setDocuments((previousDocuments) =>
      previousDocuments.filter((document) => document.id !== id)
    );

    if (selectedDocument?.id === id) {
      setSelectedDocument(null);
    }

    alert("Document deleted successfully.");
  } catch (error) {
    console.error("Document deletion failed:", error);
    alert("Failed to delete document. Please try again.");
  }
};
 const viewDocument = async (id: number) => {
  try {
    const response = await fetch(
      `http://127.0.0.1:8000/documents/${id}`
    );

    if (!response.ok) {
      throw new Error(`Failed to load document: ${response.status}`);
    }

    const data = await response.json();

    console.log("Previous document loaded:", data);

    setSelectedDocument(data);

    setTimeout(() => {
      document.querySelector(".previous-analysis")
        ?.scrollIntoView({ behavior: "smooth", block: "start" });
    }, 100);

  } catch (error) {
    console.error("Opening document failed:", error);
    alert("Unable to open previous analysis.");
  }
};

  if (loading) return <p>Loading document history...</p>;

  return (
    <section id="history-section" className="document-history">
      <h2>Document History</h2>
      <p>Your previously analyzed contracts.</p>

      {documents.length === 0 ? (
        <p>No documents analyzed yet.</p>
      ) : (
        <div className="history-list">
          {documents.map((document) => (
            <div
              className="history-card"
              key={document.id}
              onClick={() => viewDocument(document.id)}
              style={{ cursor: "pointer" }}>
              <h3>{document.filename}</h3>

              <p>
                Analyzed:{" "}
                {new Date(document.upload_date).toLocaleString()}
              </p>

              <div className="history-stats">
                <span>{document.total_pages} Pages</span>
                <span>{document.total_risks_detected} Risks</span>
                <span className="high-risk">
                  {document.high_risks} High
                </span>
                <span>{document.medium_risks} Medium</span>
                <span>{document.low_risks} Low</span>
                              <button
                className="delete-history-button"
                onClick={(event) => {
                  event.stopPropagation();
                  deleteDocument(document.id);
                }}
              >
                 🗑️
              </button>
              </div>
            </div>
          ))}
        </div>
      )}
            {selectedDocument && (
        <div className="previous-analysis">
          <h2>Previous Analysis</h2>

          <h3>{selectedDocument.filename}</h3>

          <p>
            Pages: {selectedDocument.total_pages} |
            Words: {selectedDocument.word_count}
          </p>

          <h3>Extracted Contract Text</h3>

          <pre className="contract-text">
            {selectedDocument.extracted_text}
          </pre>

          <h3>Detected Risk Clauses</h3>

          {selectedDocument.analysis_data.map((clause, index) => (
            <div className="risk-clause" key={index}>
              <strong>{clause.risk_level} RISK</strong>
              <p>{clause.clause}</p>
              <p>{clause.explanation.why_flagged}</p>
              <p>{clause.explanation.potential_impact}</p>
              <p>{clause.explanation.recommendation}</p>
              <div className="legal-references">
  <h4>⚖️ Legal References & Applicable Laws</h4>

  {(clause.legal_references ?? []).length > 0 ? (
    clause.legal_references!.map((reference, refIndex) => (
      <div className="legal-reference-card" key={refIndex}>
        <p><strong>Applicable Law:</strong> {reference.act_name}</p>
        <p><strong>Section:</strong> {reference.section}</p>
        <p><strong>Why Relevant:</strong> {reference.relevance}</p>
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
    <p>No legal references identified. Legal verification required.</p>
  )}
</div>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}

export default DocumentHistory;
