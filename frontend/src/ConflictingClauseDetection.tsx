import { useState } from "react";

interface Conflict {
  clause_1: string;
  clause_2: string;
}

interface ConflictResult {
  conflicting_clauses: Conflict[];
  total_conflicts: number;
}

function ConflictingClauseDetection() {
  const [contractText, setContractText] = useState("");
  const [result, setResult] = useState<ConflictResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const detectConflicts = async () => {
    if (!contractText.trim()) {
      setError("Please enter contract text.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch(
        "http://127.0.0.1:8000/detect-conflicting-clauses",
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
        throw new Error(data.detail || "Conflict detection failed.");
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
    <section id="conflict-section" className="conflict-detection">
      <h2>Conflicting Clause Detection</h2>
      <p>Identify potentially contradictory statements in your contract.</p>

      <textarea
        value={contractText}
        onChange={(e) => setContractText(e.target.value)}
        placeholder="Paste your contract text here..."
      />

      <button onClick={detectConflicts} disabled={loading}>
        {loading ? "Analyzing..." : "Detect Conflicts"}
      </button>

      {error && <p role="alert">{error}</p>}

      {result && (
        <div className="conflict-results">
          <h3>Total Conflicts: {result.total_conflicts}</h3>

          {result.total_conflicts === 0 ? (
            <p>No conflicts detected by the current keyword checks.</p>
          ) : (
            result.conflicting_clauses.map((conflict, index) => (
              <div className="conflict-card" key={index}>
                <h4>Conflict {index + 1}</h4>
                <p><strong>Clause 1:</strong> {conflict.clause_1}</p>
                <p><strong>Clause 2:</strong> {conflict.clause_2}</p>
              </div>
            ))
          )}
        </div>
      )}
    </section>
  );
}

export default ConflictingClauseDetection;