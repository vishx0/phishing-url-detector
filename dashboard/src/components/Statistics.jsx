import React from 'react';

const Statistics = ({ history }) => {
  const total = history.length;
  const phishingCount = history.filter(item => item.is_phishing).length;
  const legitimateCount = total - phishingCount;

  return (
    <div className="sidebar-stats">
      <div className="stat-card">
        <div className="stat-label">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="3"/></svg>
          Total Scans
        </div>
        <div className="stat-value">{total}</div>
      </div>
      
      <div className="stat-card">
        <div className="stat-label">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/></svg>
          Phishing
        </div>
        <div className="stat-value" style={{color:'var(--danger)'}}>{phishingCount}</div>
      </div>
      
      <div className="stat-card">
        <div className="stat-label">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><polyline points="9 11 11 13 15 9"/></svg>
          Clean
        </div>
        <div className="stat-value" style={{color:'var(--success)'}}>{legitimateCount}</div>
      </div>
    </div>
  );
};

export default Statistics;