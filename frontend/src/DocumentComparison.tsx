import { useState } from "react";

interface ComparisonResult {
  added_clauses: string[];
  removed_clauses: string[];
  modified_clauses: {
    original: string[];
    updated: string[];
  }[];
  total_changes: number;
  original_risk_summary: {
  high: number;
  medium: number;
  low: number;
};
modified_risk_summary: {
  high: number;
  medium: number;
  low: number;
};
}

function DocumentComparison() {
  const [originalText, setOriginalText] = useState("");
  const [modifiedText, setModifiedText] = useState("");
  const [result, setResult] = useState<ComparisonResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const compareDocuments = async () => {
    if (!originalText.trim() || !modifiedText.trim()) {
      setError("Please enter both contract versions.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch(
        "http://127.0.0.1:8000/compare-documents",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            original_text: originalText,
            modified_text: modifiedText,
          }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Comparison failed.");
      }

      setResult(data);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Something went wrong."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <section id="comparison-section" className="document-comparison">
      <h2>Document Comparison</h2>
      <p>Compare two contract versions and identify changes.</p>

      <div className="comparison-inputs">
        <div>
          <h3>Original Contract</h3>
          <textarea
            value={originalText}
            onChange={(e) => setOriginalText(e.target.value)}
            placeholder="Paste original contract text..."
          />
        </div>

        <div>
          <h3>Modified Contract</h3>
          <textarea
            value={modifiedText}
            onChange={(e) => setModifiedText(e.target.value)}
            placeholder="Paste modified contract text..."
          />
        </div>
      </div>

      <button onClick={compareDocuments} disabled={loading}>
        {loading ? "Comparing..." : "Compare Contracts"}
      </button>

      {error && <p role="alert">{error}</p>}

      {result && (
        <div className="comparison-results">
          <h3>Comparison Results</h3>
          <p>Total Changes: {result.total_changes}</p>
          <p className="comparison-summary">
  {result.total_changes === 0
    ? "Both contract versions are identical."
    : `${result.total_changes} changes detected between the two contract versions.`}
</p>
          <div className="risk-comparison">
  <h4>Risk Analysis Comparison</h4>
  <p>
  {result.modified_risk_summary.high <
  result.original_risk_summary.high
    ? "Great! High-risk clauses have decreased."
    : result.modified_risk_summary.high >
      result.original_risk_summary.high
    ? "Warning! High-risk clauses have increased."
    : "High-risk clause count remains unchanged."}
</p>

  <div>
    <h5>Original Contract</h5>
    <p>High: {result.original_risk_summary.high}</p>
    <p>Medium: {result.original_risk_summary.medium}</p>
    <p>Low: {result.original_risk_summary.low}</p>
  </div>

  <div>
    <h5>Modified Contract</h5>
    <p>High: {result.modified_risk_summary.high}</p>
    <p>Medium: {result.modified_risk_summary.medium}</p>
    <p>Low: {result.modified_risk_summary.low}</p>
  </div>
</div>

          <h4>Added Clauses ({result.added_clauses.length})</h4>
          {result.added_clauses.map((clause, index) => (
            <p key={index}>{clause}</p>
          ))}

          <h4>Removed Clauses ({result.removed_clauses.length})</h4>
          {result.removed_clauses.map((clause, index) => (
            <p key={index}>{clause}</p>
          ))}

          <h4>Modified Clauses ({result.modified_clauses.length})</h4>
          {result.modified_clauses.map((clause, index) => (
            <div key={index}>
              <p>Original: {clause.original.join(" ")}</p>
              <p>Updated: {clause.updated.join(" ")}</p>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}

export default DocumentComparison;