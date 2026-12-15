import { useState, useRef, useEffect } from "react";
import { searchBNS } from "../services/api";
import "./SearchPage.css";

/* ===================================================== */
/* ICONS                                                 */
/* ===================================================== */

function IconSearch(props) {
  return (
    <svg viewBox="0 0 24 24" fill="none" {...props}>
      <circle
        cx="11"
        cy="11"
        r="6.5"
        stroke="currentColor"
        strokeWidth="1.8"
      />
      <path
        d="M16 16l4.5 4.5"
        stroke="currentColor"
        strokeWidth="1.8"
        strokeLinecap="round"
      />
    </svg>
  );
}

function IconCheck(props) {
  return (
    <svg viewBox="0 0 24 24" fill="none" {...props}>
      <path
        d="M5 12l4.5 4.5L19 7"
        stroke="currentColor"
        strokeWidth="2"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

function IconAlert(props) {
  return (
    <svg viewBox="0 0 24 24" fill="none" {...props}>
      <circle
        cx="12"
        cy="12"
        r="9"
        stroke="currentColor"
        strokeWidth="1.8"
      />
      <path
        d="M12 8v5"
        stroke="currentColor"
        strokeWidth="1.8"
        strokeLinecap="round"
      />
      <circle
        cx="12"
        cy="16.5"
        r="1"
        fill="currentColor"
      />
    </svg>
  );
}

function IconChevron(props) {
  return (
    <svg viewBox="0 0 24 24" fill="none" {...props}>
      <path
        d="M6 9l6 6 6-6"
        stroke="currentColor"
        strokeWidth="1.8"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

function IconScale(props) {
  return (
    <svg viewBox="0 0 24 24" fill="none" {...props}>
      <path
        d="M12 3v18M6 7h12M6 7l-3.5 7a3.5 3.5 0 007 0L6 7zM18 7l-3.5 7a3.5 3.5 0 007 0L18 7zM8.5 21h7"
        stroke="currentColor"
        strokeWidth="1.6"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

function IconDocument(props) {
  return (
    <svg viewBox="0 0 24 24" fill="none" {...props}>
      <path
        d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8l-6-6z"
        stroke="currentColor"
        strokeWidth="1.8"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <path
        d="M14 2v6h6M16 13H8M16 17H8M10 9H8"
        stroke="currentColor"
        strokeWidth="1.8"
        strokeLinecap="round"
      />
    </svg>
  );
}

function IconArrowRight(props) {
  return (
    <svg viewBox="0 0 24 24" fill="none" {...props}>
      <path
        d="M5 12h14M13 6l6 6-6 6"
        stroke="currentColor"
        strokeWidth="1.8"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

/* ===================================================== */
/* PIPELINE ICONS                                        */
/* ===================================================== */

function PipelineIcon({ kind, ...props }) {
  switch (kind) {
    case "query":
      return (
        <svg viewBox="0 0 24 24" fill="none" {...props}>
          <path
            d="M4 6h16M4 12h10M4 18h14"
            stroke="currentColor"
            strokeWidth="1.8"
            strokeLinecap="round"
          />
        </svg>
      );

    case "embed":
      return (
        <svg viewBox="0 0 24 24" fill="none" {...props}>
          <circle cx="6" cy="6" r="2" fill="currentColor" />
          <circle cx="18" cy="6" r="2" fill="currentColor" />
          <circle cx="12" cy="18" r="2" fill="currentColor" />
          <path
            d="M7.5 7.5L16.5 7.5M7.5 8L11 16M16.5 8L13 16"
            stroke="currentColor"
            strokeWidth="1.4"
          />
        </svg>
      );

    case "retrieve":
      return (
        <svg viewBox="0 0 24 24" fill="none" {...props}>
          <rect
            x="4"
            y="4"
            width="16"
            height="4"
            rx="1"
            stroke="currentColor"
            strokeWidth="1.8"
          />
          <rect
            x="4"
            y="10"
            width="16"
            height="4"
            rx="1"
            stroke="currentColor"
            strokeWidth="1.8"
            opacity="0.6"
          />
          <rect
            x="4"
            y="16"
            width="16"
            height="4"
            rx="1"
            stroke="currentColor"
            strokeWidth="1.8"
            opacity="0.3"
          />
        </svg>
      );

    case "rerank":
      return (
        <svg viewBox="0 0 24 24" fill="none" {...props}>
          <path
            d="M7 4v16M7 20l-3-3M7 20l3-3M17 20V4M17 4l-3 3M17 4l3 3"
            stroke="currentColor"
            strokeWidth="1.8"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        </svg>
      );

    case "llm":
      return <IconDocument {...props} />;

    default:
      return null;
  }
}

/* ===================================================== */
/* ANSWER PARSER                                         */
/* ===================================================== */

function parseLegalAnswer(raw) {
  if (!raw) return null;

  const mostMatch = raw.match(
    /Most relevant sections:([\s\S]*?)(?=Other potentially relevant sections:|Explanation:|$)/i
  );

  const otherMatch = raw.match(
    /Other potentially relevant sections:([\s\S]*?)(?=Explanation:|$)/i
  );

  const explMatch = raw.match(/Explanation:([\s\S]*)$/i);

  function parseBullets(block) {
    if (!block) return [];

    const lines = block
      .split("\n")
      .map((l) => l.trim())
      .filter(Boolean);

    const items = [];
    let current = null;

    for (const line of lines) {
      const bullet = line.match(
        /^-\s*Section\s+([^\u2014-]+)[\u2014-]\s*(.+)$/i
      );

      if (bullet) {
        if (current) items.push(current);

        current = {
          section: bullet[1].trim(),
          heading: bullet[2].trim(),
          reason: "",
        };
      } else if (/^Reason:/i.test(line) && current) {
        current.reason = line.replace(/^Reason:\s*/i, "").trim();
      } else if (current) {
        current.reason = current.reason ? `${current.reason} ${line}` : line;
      }
    }

    if (current) items.push(current);

    return items;
  }

  const mostRelevant = parseBullets(mostMatch && mostMatch[1]);
  const otherRelevant = parseBullets(otherMatch && otherMatch[1]);
  const explanation = explMatch
    ? explMatch[1].replace(/Important:[\s\S]*$/i, "").trim()
    : "";

  const structured =
    mostRelevant.length > 0 || otherRelevant.length > 0 || explanation;

  if (!structured) return null;

  return { mostRelevant, otherRelevant, explanation };
}

/* ===================================================== */
/* RESULT CARD COMPONENT                                 */
/* ===================================================== */

function ResultCard({ result, rank }) {
  const [isExpanded, setIsExpanded] = useState(false);

  return (
    <article className={`result-card ${isExpanded ? "is-expanded" : ""}`}>
      <div
        className="result-card-header"
        onClick={() => setIsExpanded((prev) => !prev)}
      >
        <div className="result-meta">
          <span className="rank-badge">#{rank}</span>
          <span className="section-number">Section {result.section}</span>
          {result.score !== undefined && (
            <span className="score-badge">
              {(result.score * 100).toFixed(0)}% Relevance
            </span>
          )}
        </div>

        <h3 className="result-title">
          {result.heading || result.title || `Section ${result.section}`}
        </h3>

        <button
          type="button"
          className="expand-toggle"
          aria-label="Toggle section body"
        >
          <IconChevron
            className={`chevron-icon ${isExpanded ? "is-open" : ""}`}
          />
        </button>
      </div>

      <p className="result-snippet">
        {result.text || result.content || result.description}
      </p>

      {isExpanded && result.full_text && (
        <div className="result-body">
          <hr className="result-divider" />
          <p className="full-text">{result.full_text}</p>
        </div>
      )}
    </article>
  );
}

/* ===================================================== */
/* PIPELINE COMPONENT                                    */
/* ===================================================== */

function Pipeline({ loading, hasResults }) {
  const steps = [
    {
      key: "query",
      title: "Query Processing",
      description: "Fact pattern parsing",
    },
    {
      key: "embed",
      title: "Dense Embedding",
      description: "BGE-M3 vector generation",
    },
    {
      key: "retrieve",
      title: "Candidate Search",
      description: "Top 50 ANN retrieval",
    },
    {
      key: "rerank",
      title: "Cross-Encoder",
      description: "Re-ranking evaluation",
    },
    {
      key: "llm",
      title: "Synthesis",
      description: "Analysis & follow-up",
    },
  ];

  return (
    <section className="pipeline-container">
      <div className="pipeline-steps">
        {steps.map((step, index) => {
          const isLast = index === steps.length - 1;
          const done = isLast ? hasResults : hasResults || loading;
          const active = loading && !hasResults;

          return (
            <div className="pipeline-step-item" key={step.key}>
              <div
                className={`pipeline-step ${done ? "is-done" : ""} ${
                  active ? "is-active" : ""
                }`}
              >
                <div className="step-icon-container">
                  {done ? (
                    <IconCheck className="step-check" />
                  ) : (
                    <PipelineIcon kind={step.key} className="step-glyph" />
                  )}
                </div>

                <div className="step-text">
                  <span className="step-title">{step.title}</span>
                  <span className="step-desc">{step.description}</span>
                </div>
              </div>

              {!isLast && (
                <div
                  className={`pipeline-divider ${done ? "is-done" : ""}`}
                />
              )}
            </div>
          );
        })}
      </div>
    </section>
  );
}

/* ===================================================== */
/* MAIN PAGE                                             */
/* ===================================================== */

export default function SearchPage() {
  const [query, setQuery] = useState(
    "Someone stole my mobile phone from my pocket while I was travelling on a bus."
  );

  const [mode, setMode] = useState("quick");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [followUp, setFollowUp] = useState(null);
  const [followUpAnswer, setFollowUpAnswer] = useState("");

  const textareaRef = useRef(null);

  useEffect(() => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = `${Math.min(el.scrollHeight, 200)}px`;
  }, [query]);

  async function quickSearch(searchQuery = query) {
    if (!searchQuery.trim()) return;

    setLoading(true);
    setError("");
    setResult(null);
    setFollowUp(null);
    setFollowUpAnswer("");

    try {
      const data =
        typeof searchBNS === "function"
          ? await searchBNS(searchQuery)
          : await fetch(
              `http://127.0.0.1:8000/search/bns?q=${encodeURIComponent(
                searchQuery
              )}&candidates=50&limit=10`
            ).then((res) => {
              if (!res.ok) {
                throw new Error("Unable to search the legal database.");
              }
              return res.json();
            });

      setResult(data);

      if (data.follow_up?.needs_follow_up) {
        setFollowUp(data.follow_up);
      }
    } catch (err) {
      console.error(err);
      setError(err.message || "Unable to search the legal database.");
    } finally {
      setLoading(false);
    }
  }

  function handleKeyDown(event) {
    if (event.key === "Enter" && !event.shiftKey && mode === "quick") {
      event.preventDefault();
      quickSearch();
    }
  }

  function selectFollowUpOption(option) {
    setFollowUpAnswer(option);
  }

  function handleFollowUpSubmit() {
    if (!followUpAnswer.trim()) return;
    const combinedQuery = `${query}\n\nAdditional details: ${followUpAnswer}`;
    setQuery(combinedQuery);
    quickSearch(combinedQuery);
  }

  const parsedAnswer = result?.answer
    ? parseLegalAnswer(result.answer)
    : null;

  return (
    <div className="bns-root">
      <header className="navbar">
        <div className="navbar-container">
          <div className="brand">
            <IconScale className="brand-icon" />
            <span className="brand-name">BNS Legal Intelligence</span>
            <span className="brand-tag">Bharatiya Nyaya Sanhita</span>
          </div>

          <div className="nav-actions">
            <span className="status-badge">Database: Active (2024–2026)</span>
          </div>
        </div>
      </header>

      <main className="search-page">
        <section className="hero">
          <h1>Indian Legal Assistance</h1>
          <p className="hero-description">
            Understand the law through statutory provisions, legal evidence, and
            structured reasoning.
          </p>
        </section>

        <section className="search-section">
          <div className="mode-toggle-group">
            <button
              type="button"
              className={`mode-tab ${mode === "quick" ? "is-active" : ""}`}
              onClick={() => setMode("quick")}
            >
              Quick Search
            </button>

            <button
              type="button"
              className={`mode-tab ${mode === "guided" ? "is-active" : ""}`}
              onClick={() => setMode("guided")}
            >
              Guided Analysis
            </button>
          </div>

          <div className={`search-box ${loading ? "is-loading" : ""}`}>
            <textarea
              ref={textareaRef}
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Describe your legal situation or scenario..."
              rows={2}
            />

            <div className="search-footer">
              <span className="search-hint">
                Press <b>Enter</b> to search, <b>Shift + Enter</b> for new line
              </span>

              <button
                type="button"
                className="search-button"
                onClick={() => quickSearch()}
                disabled={loading || !query.trim()}
              >
                {loading ? (
                  <span className="btn-spinner" aria-hidden="true" />
                ) : (
                  <IconSearch className="btn-icon" />
                )}
                <span>{loading ? "Processing..." : "Search Database"}</span>
              </button>
            </div>
          </div>
        </section>

        <Pipeline loading={loading} hasResults={Boolean(result)} />

        {error && (
          <div className="error-box">
            <IconAlert className="error-icon" />
            <div>
              <div className="error-title">Query Processing Error</div>
              <div className="error-message">{error}</div>
            </div>
          </div>
        )}

        {result && (
          <div className="results-container">
            {result.retrieval_query && (
              <div className="retrieval-query-panel">
                <span className="query-label">Expanded Retrieval Query</span>
                <p className="query-text">{result.retrieval_query}</p>
              </div>
            )}

            {result.answer && (
              <section className="answer-section">
                <div className="section-header">
                  <h2>Legal Synthesis & Analysis</h2>
                </div>

                <div className="answer-card">
                  {parsedAnswer ? (
                    <div className="answer-structured">
                      {parsedAnswer.mostRelevant.length > 0 && (
                        <div className="answer-block">
                          <h3 className="answer-block-title">
                            Primary Provisions
                          </h3>
                          <div className="chip-grid">
                            {parsedAnswer.mostRelevant.map((item, i) => (
                              <div
                                className="chip-card primary"
                                key={`most-${i}`}
                              >
                                <div className="chip-header">
                                  <span className="section-badge">
                                    Section {item.section}
                                  </span>
                                  <span className="section-title">
                                    {item.heading}
                                  </span>
                                </div>
                                {item.reason && (
                                  <p className="chip-reason">{item.reason}</p>
                                )}
                              </div>
                            ))}
                          </div>
                        </div>
                      )}

                      {parsedAnswer.otherRelevant.length > 0 && (
                        <div className="answer-block">
                          <h3 className="answer-block-title">
                            Secondary Provisions
                          </h3>
                          <div className="chip-grid">
                            {parsedAnswer.otherRelevant.map((item, i) => (
                              <div
                                className="chip-card secondary"
                                key={`other-${i}`}
                              >
                                <div className="chip-header">
                                  <span className="section-badge secondary">
                                    Section {item.section}
                                  </span>
                                  <span className="section-title">
                                    {item.heading}
                                  </span>
                                </div>
                                {item.reason && (
                                  <p className="chip-reason">{item.reason}</p>
                                )}
                              </div>
                            ))}
                          </div>
                        </div>
                      )}

                      {parsedAnswer.explanation && (
                        <div className="answer-block">
                          <h3 className="answer-block-title">
                            Statutory Context
                          </h3>
                          <div className="explanation-text">
                            {parsedAnswer.explanation}
                          </div>
                        </div>
                      )}
                    </div>
                  ) : (
                    <div className="answer-content-raw">{result.answer}</div>
                  )}
                </div>

                <div className="disclaimer">
                  <b>Notice:</b> Automated retrieval is designed for research
                  assistance. Verify provisions against official statutory
                  notifications.
                </div>
              </section>
            )}

            {followUp?.needs_follow_up && (
              <section className="guided-container">
                <div className="guided-card">
                  <div className="guided-header">
                    <span className="guided-kicker">Guided Analysis</span>
                    <h2>Help us narrow this down</h2>
                    <p>
                      One additional fact may help distinguish between the
                      relevant provisions.
                    </p>
                  </div>

                  <div className="guided-question">
                    <span className="question-label">Follow-up question</span>
                    <h3>{followUp.question}</h3>
                    {followUp.reason && (
                      <p className="question-reason">{followUp.reason}</p>
                    )}
                  </div>

                  {followUp.options?.length > 0 && (
                    <div className="question-options">
                      {followUp.options.map((option, index) => {
                        const selected = followUpAnswer === option;
                        return (
                          <button
                            key={index}
                            type="button"
                            className={`question-option ${
                              selected ? "is-selected" : ""
                            }`}
                            onClick={() => selectFollowUpOption(option)}
                          >
                            <span>{option}</span>
                            <IconArrowRight />
                          </button>
                        );
                      })}
                    </div>
                  )}

                  <div className="custom-answer">
                    <textarea
                      value={followUpAnswer}
                      onChange={(e) => setFollowUpAnswer(e.target.value)}
                      placeholder="Or describe your answer..."
                      rows={3}
                    />

                    <button
                      type="button"
                      className="search-button"
                      onClick={handleFollowUpSubmit}
                      disabled={!followUpAnswer.trim()}
                    >
                      <IconArrowRight className="btn-icon" />
                      <span>Continue</span>
                    </button>
                  </div>
                </div>
              </section>
            )}

            {result.follow_up && !result.follow_up.needs_follow_up && (
              <section className="guided-container">
                <div className="guided-card completed">
                  <div className="guided-header">
                    <span className="guided-kicker">Analysis Complete</span>
                    <h2>No additional facts required</h2>
                    <p>
                      The available information was sufficient for the current
                      analysis.
                    </p>
                  </div>
                </div>
              </section>
            )}

            {result.results?.length > 0 && (
              <section className="results-section">
                <div className="results-header">
                  <div>
                    <h2>Statutory Evidence</h2>
                    <p>Ranked primary provisions retrieved for the query.</p>
                  </div>

                  <div className="result-count">
                    {result.results.length} provisions match
                  </div>
                </div>

                <div className="results-list">
                  {result.results.map((item, index) => (
                    <ResultCard
                      key={`${item.section}-${index}`}
                      result={item}
                      rank={index + 1}
                    />
                  ))}
                </div>
              </section>
            )}
          </div>
        )}
      </main>
    </div>
  );
}