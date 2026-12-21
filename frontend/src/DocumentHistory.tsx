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
  }[];
}

function DocumentHistory() {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedDocument, setSelectedDocument] =
  useState<DocumentDetails | null>(null);

  useEffect(() => {
    fetch("http://127.0.0.1:8000/documents")
      .then((response) => response.json())
      .then((data) => setDocuments(data.documents))
      .catch((error) => console.error("History loading failed:", error))
      .finally(() => setLoading(false));
  }, []);
  const viewDocument = async (id: number) => {
  try {
    const response = await fetch(
      `http://127.0.0.1:8000/documents/${id}`
    );

    if (!response.ok) {
      throw new Error("Unable to load document details.");
    }

    const data = await response.json();
    setSelectedDocument(data);
  } catch (error) {
    console.error(error);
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
            </div>
          ))}
        </div>
      )}
    </section>
  );
}

export default DocumentHistory;
