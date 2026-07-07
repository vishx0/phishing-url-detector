import React, { useState } from 'react';

const URLChecker = ({ onCheck, token }) => {
  const [url, setUrl] = useState('');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [reported, setReported] = useState(false);

  const [showDeepDive, setShowDeepDive] = useState(false);

  const checkUrl = async () => {
    if (!url.trim()) {
      setError('Please enter a URL');
      return;
    }

    setLoading(true);
    setError('');
    setResult(null);
    setReported(false);

    try {
      const response = await fetch('http://localhost:8000/api/explain/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({ url: url.trim() }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      setResult(data);
      onCheck(data);
    } catch (err) {
      setError('Connection failed. Please ensure the backend is active.');
      console.error('Error:', err);
    } finally {
      setLoading(false);
    }
  };

  const submitFeedback = async (actualIsPhishing) => {
    try {
      const response = await fetch('http://localhost:8000/api/feedback/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
          url: result.url,
          predicted_is_phishing: result.is_phishing,
          actual_is_phishing: actualIsPhishing,
          phishing_probability: result.phishing_probability,
          user_comment: "User reported incorrect classification"
        }),
      });

      if (response.ok) {
        setReported(true);
      }
    } catch (err) {
      console.error('Feedback submission failed:', err);
    }
  };

  const getFeaturesByCategory = (allFeatures) => {
    const categories = {
      lexical: [],
      network: [],
      content: []
    };

    Object.entries(allFeatures).forEach(([key, val]) => {
      if (key.startsWith('count_') || key.includes('length') || key === 'embed_domain') {
        categories.lexical.push({ name: key, value: val });
      } else if (key.includes('ssl') || key.includes('dns') || key.includes('whois') || key.includes('ip')) {
        categories.network.push({ name: key, value: val });
      } else {
        categories.content.push({ name: key, value: val });
      }
    });

    return categories;
  };

  const circumference = 2 * Math.PI * 90;
  const offset = result ? circumference - (result.phishing_probability * circumference) : circumference;

  return (
    <div className="dashboard-card">
      <h2>
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" style={{width:'18px', marginRight:'8px'}}><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg>
        URL Safety Engine
      </h2>
      
      <div className="input-group">
        <input
          type="url"
          placeholder="Paste URL for deep scan..."
          value={url}
          onChange={(e) => setUrl(e.target.value)}
          onKeyPress={(e) => e.key === 'Enter' && checkUrl()}
          disabled={loading}
        />
        <button onClick={checkUrl} disabled={loading} className="check-button">
          {loading ? <span className="spinner"></span> : 'Scan Now'}
        </button>
      </div>

      {error && <div className="error-message" style={{marginTop:'16px'}}>{error}</div>}

      {result && (
        <div className="result-card">
          <div className="result-main">
            <div className="gauge-container">
              <svg className="gauge-svg" width="200" height="200">
                <circle className="gauge-bg" cx="100" cy="100" r="90" />
                <circle 
                  className="gauge-fill" 
                  cx="100" cy="100" r="90" 
                  style={{ 
                    strokeDasharray: circumference, 
                    strokeDashoffset: offset,
                    stroke: result.is_phishing ? 'var(--danger)' : 'var(--success)'
                  }} 
                />
              </svg>
              <div className="gauge-content">
                <span className="gauge-value" style={{color: result.is_phishing ? 'var(--danger)' : 'var(--success)'}}>
                  {Math.round(result.phishing_probability * 100)}%
                </span>
                <span className="gauge-label">Threat Level</span>
              </div>
            </div>

            <div className="result-details">
              <div className={`safety-status ${result.is_phishing ? 'danger' : 'safe'}`}>
                <div className="status-header">
                  {result.is_phishing ? (
                    <svg viewBox="0 0 24 24" fill="none" stroke="#e11d48" strokeWidth="2.5"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>
                  ) : (
                    <svg viewBox="0 0 24 24" fill="none" stroke="#16a34a" strokeWidth="2.5"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><polyline points="9 11 11 13 15 9"/></svg>
                  )}
                  <h3 style={{color: result.is_phishing ? '#991b1b' : '#065f46'}}>
                    {result.is_phishing ? 'Malicious URL Detected' : 'No Threat Found'}
                  </h3>
                </div>
                <p className="explanation-text">{result.explanation}</p>
              </div>
              
              <div className="metrics-grid">
                <div className="metric-item">
                  <span className="label">Confidence</span>
                  <span className="value" style={{color: result.is_phishing ? 'var(--danger)' : 'var(--success)'}}>{result.confidence}</span>
                </div>
                <div className="metric-item" style={{display:'flex', alignItems:'flex-end'}}>
                  <button className="view-report-btn" onClick={() => setShowDeepDive(true)}>View Full Report</button>
                </div>
              </div>

              {!reported ? (
                <div className="feedback-section" style={{marginTop: '24px', paddingTop: '24px', borderTop: '1px solid var(--border)'}}>
                  <p style={{fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: '12px'}}>Was this result incorrect?</p>
                  <div style={{display: 'flex', gap: '10px'}}>
                    <button 
                      className="feedback-btn" 
                      onClick={() => submitFeedback(!result.is_phishing)}
                      style={{fontSize: '0.75rem', padding: '6px 12px', borderRadius: '8px', border: '1px solid var(--border)', cursor: 'pointer', background: 'transparent', color: 'var(--text-main)'}}
                    >
                      Report Incorrect
                    </button>
                  </div>
                </div>
              ) : (
                <div style={{marginTop: '24px', color: 'var(--success)', fontSize: '0.85rem', fontWeight: '600'}}>
                  ✓ Thank you for your feedback!
                </div>
              )}
            </div>
          </div>

          <div className="features-section" style={{marginTop:'32px'}}>
            <h4>Top Contributing Signals</h4>
            <div className="features-list" style={{display:'grid', gridTemplateColumns:'1fr 1fr', gap:'0 24px'}}>
              {result.top_features.slice(0, 6).map((feat, idx) => (
                <div key={idx} className="feature-row">
                  <span className="feature-name">{feat.feature.replace(/_/g, ' ')}</span>
                  <div className="feature-bar-bg">
                    <div 
                      className="feature-bar-fill" 
                      style={{ 
                        width: `${Math.min(100, feat.importance * 500)}%`,
                        background: result.is_phishing ? 'var(--danger)' : 'var(--primary)'
                      }}
                    ></div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {showDeepDive && (
        <div className="modal-overlay" onClick={() => setShowDeepDive(false)}>
          <div className="modal-content animate-slide-up" onClick={e => e.stopPropagation()}>
            <div className="modal-header">
              <h3>Deep Dive Threat Report</h3>
              <button className="close-btn" onClick={() => setShowDeepDive(false)}>&times;</button>
            </div>
            <div className="modal-body">
              <div className="report-summary">
                <div className={`status-pill ${result.is_phishing ? 'phishing' : 'legitimate'}`}>
                  {result.is_phishing ? 'PHISHING INDICATED' : 'LEGITIMATE INDICATED'}
                </div>
                <p className="url-breadcrumb">{result.url}</p>
              </div>

              {Object.entries(getFeaturesByCategory(result.all_features)).map(([cat, features]) => (
                <div key={cat} className="feature-category">
                  <h4 className="category-title">{cat.toUpperCase()} ANALYSIS</h4>
                  <div className="category-grid">
                    {features.map((f, i) => (
                      <div key={i} className="mini-stat">
                        <span className="ms-label">{f.name.replace(/_/g, ' ')}</span>
                        <span className="ms-value">{typeof f.value === 'number' ? f.value.toFixed(2) : f.value}</span>
                      </div>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default URLChecker;