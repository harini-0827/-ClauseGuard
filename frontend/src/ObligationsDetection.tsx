import { useState } from "react";

interface ObligationsResult {
  obligations: string[];
  total_obligations: number;
}

function ObligationsDetection() {
  const [contractText, setContractText] = useState("");
  const [result, setResult] = useState<ObligationsResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const detectObligations = async () => {
    if (!contractText.trim()) {
      setError("Please enter contract text.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch(
        "http://127.0.0.1:8000/detect-obligations",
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
    <section id="obligations-section" className="obligations-section">
      <h2>Obligations & Deadlines</h2>
      <p>Identify important responsibilities and deadlines in your contract.</p>

      <textarea
        value={contractText}
        onChange={(e) => setContractText(e.target.value)}
        placeholder="Paste your contract text here..."
      />

      <button onClick={detectObligations} disabled={loading}>
        {loading ? "Analyzing..." : "Detect Obligations"}
      </button>

      {error && <p role="alert">{error}</p>}

      {result && (
        <div className="obligations-results">
          <h3>Total Obligations: {result.total_obligations}</h3>

          {result.obligations.length === 0 ? (
            <p>No obligations detected by the current pattern checks.</p>
          ) : (
            result.obligations.map((obligation, index) => (
              <div className="obligation-card" key={index}>
                <span>Obligation {index + 1}</span>
                <p>{obligation}</p>
              </div>
            ))
          )}
        </div>
      )}
    </section>
  );
}

export default ObligationsDetection;