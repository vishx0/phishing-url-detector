import React from 'react';

const ScanLog = ({ history, onBack }) => {
  return (
    <div className="dashboard-card animate-slide-up" style={{width: '100%', minHeight: '600px'}}>
      <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '32px'}}>
        <h2>Detailed Activity Log</h2>
        <button className="check-button" style={{height:'40px', padding:'0 16px'}} onClick={onBack}>Back to Dashboard</button>
      </div>

      <div className="table-container">
        <table className="data-table">
          <thead>
            <tr>
              <th>Timestamp</th>
              <th>URL Address</th>
              <th>Classification</th>
              <th>Risk Score</th>
              <th>Confidence</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {history.length === 0 ? (
              <tr>
                <td colSpan="6" style={{textAlign: 'center', padding: '48px', color: 'var(--text-muted)'}}>
                  No scan records found in memory.
                </td>
              </tr>
            ) : (
              history.map((item, idx) => (
                <tr key={idx}>
                  <td>{new Date().toLocaleTimeString()}</td>
                  <td className="url-cell" title={item.url}>{item.url}</td>
                  <td>
                    <span className={`badge ${item.is_phishing ? 'phishing' : 'legitimate'}`}>
                      {item.is_phishing ? 'Phishing' : 'Clean'}
                    </span>
                  </td>
                  <td style={{fontWeight: '700', color: item.is_phishing ? 'var(--danger)' : 'var(--success)'}}>
                    {Math.round(item.phishing_probability * 100)}%
                  </td>
                  <td>{item.confidence}</td>
                  <td>
                    <button className="icon-btn">
                      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" style={{width:'14px'}}><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>
                    </button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default ScanLog;