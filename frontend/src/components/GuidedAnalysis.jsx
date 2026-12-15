import { useState } from "react";
import "./GuidedAnalysis.css";

export default function GuidedAnalysis({ initialQuery, onComplete }) {
  const [step, setStep] = useState(1);
  const [incidentType, setIncidentType] = useState("theft");
  const [hasViolence, setHasViolence] = useState("no");
  const [valueEstimate, setValueEstimate] = useState("under_50k");
  const [analyzing, setAnalyzing] = useState(false);

  async function handleRunAnalysis() {
    setAnalyzing(true);

    // Formulate an enriched retrieval query based on guided choices
    const enrichedQuery = `${initialQuery} [Offense Type: ${incidentType.toUpperCase()}, Violence/Force: ${hasViolence}, Value: ${valueEstimate}]`;

    try {
      const response = await fetch(
        `http://127.0.0.1:8000/search/bns?q=${encodeURIComponent(
          enrichedQuery
        )}&candidates=50&limit=10`
      );
      const data = await response.json();
      if (onComplete) onComplete(data);
    } catch (err) {
      console.error("Guided analysis failed:", err);
    } finally {
      setAnalyzing(false);
    }
  }

  return (
    <div className="guided-analysis-card">
      <div className="guided-header">
        <span className="guided-badge">Step {step} of 2</span>
        <h3 className="guided-title">Structured Fact Classification</h3>
      </div>

      {step === 1 && (
        <div className="guided-step">
          <label className="guided-label">Primary Incident Nature</label>
          <div className="guided-options">
            {[
              { id: "theft", label: "Property / Theft / Dishonest Removal" },
              { id: "hurt", label: "Physical Injury / Assault / Bodily Harm" },
              { id: "fraud", label: "Financial Fraud / Cheating / Impersonation" },
              { id: "cyber", label: "Digital / Cybercrime / Unauthorized Access" },
            ].map((opt) => (
              <button
                key={opt.id}
                type="button"
                className={`option-btn ${incidentType === opt.id ? "selected" : ""}`}
                onClick={() => setIncidentType(opt.id)}
              >
                {opt.label}
              </button>
            ))}
          </div>

          <button
            type="button"
            className="guided-next-btn"
            onClick={() => setStep(2)}
          >
            Continue to Aggravating Factors →
          </button>
        </div>
      )}

      {step === 2 && (
        <div className="guided-step">
          <label className="guided-label">Was force, threat, or weapon used?</label>
          <div className="guided-options inline">
            {[
              { id: "no", label: "No Force / Passive Removal" },
              { id: "threat", label: "Threat of Injury" },
              { id: "violence", label: "Active Physical Force / Weapon" },
            ].map((opt) => (
              <button
                key={opt.id}
                type="button"
                className={`option-btn ${hasViolence === opt.id ? "selected" : ""}`}
                onClick={() => setHasViolence(opt.id)}
              >
                {opt.label}
              </button>
            ))}
          </div>

          <label className="guided-label" style={{ marginTop: "1rem" }}>
            Estimated Property Value / Loss Scope
          </label>
          <div className="guided-options inline">
            {[
              { id: "under_50k", label: "Under ₹50,000" },
              { id: "over_50k", label: "₹50,000 - ₹5,000,000" },
              { id: "high_value", label: "High Value / Public Property" },
            ].map((opt) => (
              <button
                key={opt.id}
                type="button"
                className={`option-btn ${valueEstimate === opt.id ? "selected" : ""}`}
                onClick={() => setValueEstimate(opt.id)}
              >
                {opt.label}
              </button>
            ))}
          </div>

          <div className="guided-actions">
            <button
              type="button"
              className="guided-back-btn"
              onClick={() => setStep(1)}
            >
              ← Back
            </button>
            <button
              type="button"
              className="guided-submit-btn"
              onClick={handleRunAnalysis}
              disabled={analyzing}
            >
              {analyzing ? "Running Deep Analysis..." : "Execute Guided Search"}
            </button>
          </div>
        </div>
      )}
    </div>
  );
}