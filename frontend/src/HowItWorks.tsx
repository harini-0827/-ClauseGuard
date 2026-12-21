function HowItWorks() {
  return (
    <section className="how-it-works">
      <h2>How ClauseGuard Works</h2>
      <p className="section-description">
        Analyze your contracts in three simple steps.
      </p>

      <div className="steps-container">
        <div className="step-card">
          <span className="step-number">01</span>
          <h3>Upload Contract</h3>
          <p>
            Upload your PDF agreement securely to begin the
            contract analysis process.
          </p>
        </div>

        <div className="step-card">
          <span className="step-number">02</span>
          <h3>Analyze Document</h3>
          <p>
            ClauseGuard examines contract content to identify
            potential risks, missing clauses and conflicts.
          </p>
        </div>

        <div className="step-card">
          <span className="step-number">03</span>
          <h3>Review Insights</h3>
          <p>
            Review detected issues, understand potential
            impacts and explore suggested improvements.
          </p>
        </div>
      </div>
    </section>
  );
}

export default HowItWorks;