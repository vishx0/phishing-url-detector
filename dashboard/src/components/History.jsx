import React from 'react';

const History = ({ history }) => {
  if (history.length === 0) {
    return (
      <div className="empty-state">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" style={{width:'48px', opacity:0.2, marginBottom:'12px'}}><path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"/></svg>
        <p>Your scan history will appear here.</p>
      </div>
    );
  }

  return (
    <div className="history-list">
      {history.map((item, index) => (
        <div key={index} className="history-item">
          <div className={`history-icon ${item.is_phishing ? 'phishing' : 'legitimate'}`}>
            {item.is_phishing ? (
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/></svg>
            ) : (
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><polyline points="9 11 11 13 15 9"/></svg>
            )}
          </div>
          <div className="history-info">
            <span className="history-url">{item.url}</span>
            <div className="history-meta">
              <span style={{color: item.is_phishing ? 'var(--danger)' : 'var(--success)', fontWeight:'700'}}>
                {item.is_phishing ? 'Malicious' : 'Safe'}
              </span>
              <span style={{margin:'0 6px'}}>•</span>
              <span>{Math.round(item.phishing_probability * 100)}% risk</span>
            </div>
          </div>
        </div>
      ))}
    </div>
  );
};

export default History;