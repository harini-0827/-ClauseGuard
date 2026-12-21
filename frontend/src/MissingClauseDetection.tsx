import { useState } from "react";

interface MissingClauseResult {
  missing_clauses: string[];
  total_missing_clauses: number;
}

function MissingClauseDetection() {
  const [contractText, setContractText] = useState("");
  const [result, setResult] = useState<MissingClauseResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const detectMissingClauses = async () => {
    if (!contractText.trim()) {
      setError("Please enter contract text.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch(
        "http://127.0.0.1:8000/detect-missing-clauses",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            original_text: contractText,
            modified_text: "",
          }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Detection failed.");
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
    <section id="missing-section" className="missing-clause-section">
      <h2>Missing Clause Detection</h2>
      <p>Identify potentially missing clauses in your contract.</p>

      <textarea
        value={contractText}
        onChange={(e) => setContractText(e.target.value)}
        placeholder="Paste your contract text here..."
      />

      <button onClick={detectMissingClauses} disabled={loading}>
        {loading ? "Analyzing..." : "Detect Missing Clauses"}
      </button>

      {error && <p role="alert">{error}</p>}

      {result && (
        <div className="missing-clause-results">
          <h3>
            Missing Clauses: {result.total_missing_clauses}
          </h3>

          {result.missing_clauses.length === 0 ? (
            <p>No missing clauses detected by the keyword check.</p>
          ) : (
            result.missing_clauses.map((clause, index) => (
              <div className="missing-clause-card" key={index}>
                {clause}
              </div>
            ))
          )}
        </div>
      )}
    </section>
  );
}

export default MissingClauseDetection;