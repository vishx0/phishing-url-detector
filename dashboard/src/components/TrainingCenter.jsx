import React, { useState, useEffect } from 'react';

const TrainingCenter = ({ token }) => {
  const [feedback, setFeedback] = useState([]);
  const [loading, setLoading] = useState(true);
  const [retraining, setRetraining] = useState(false);
  const [message, setMessage] = useState({ text: '', type: '' });

  const fetchFeedback = async () => {
    setLoading(true);
    try {
      const response = await fetch('http://localhost:8000/api/feedback/', {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      const data = await response.json();
      setFeedback(data.feedback || []);
    } catch (err) {
      console.error('Failed to fetch feedback:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchFeedback();
  }, []);

  const triggerRetraining = async () => {
    if (feedback.length === 0) return;
    
    setRetraining(true);
    setMessage({ text: 'Model retraining in progress... please wait.', type: 'info' });
    
    try {
      const response = await fetch('http://localhost:8000/api/feedback/retrain/', {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${token}` }
      });
      
      if (response.ok) {
        setMessage({ text: 'Model successfully updated with new intelligence!', type: 'success' });
        setFeedback([]); // Clear local list
      } else {
        throw new Error('Retraining failed');
      }
    } catch (err) {
      setMessage({ text: 'Error during retraining process.', type: 'danger' });
    } finally {
      setRetraining(false);
    }
  };

  return (
    <div className="dashboard-card animate-slide-up" style={{minHeight: '600px'}}>
      <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '32px'}}>
        <div>
          <h2 style={{margin:0}}>AI Training Center</h2>
          <p style={{color: 'var(--text-muted)', marginTop: '4px'}}>Review user reports and evolve the neural network</p>
        </div>
        <button 
          className="check-button" 
          disabled={retraining || feedback.length === 0}
          onClick={triggerRetraining}
          style={{background: 'var(--primary)', height: '44px'}}
        >
          {retraining ? <span className="spinner"></span> : `Retrain Model (${feedback.length})`}
        </button>
      </div>

      {message.text && (
        <div className={`status-pill ${message.type}`} style={{marginBottom: '24px', padding: '12px 20px', borderRadius: '12px', width: '100%', textAlign: 'center'}}>
          {message.text}
        </div>
      )}

      <div className="feedback-list">
        {loading ? (
          <div style={{textAlign: 'center', padding: '100px'}}><span className="spinner" style={{borderColor: 'var(--primary)', borderTopColor: 'transparent'}}></span></div>
        ) : feedback.length === 0 ? (
          <div className="empty-state" style={{padding: '100px'}}>
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" style={{width: '64px', opacity: 0.1, marginBottom: '20px'}}><path d="M12 2v8m0 0l-3-3m3 3l3-3M2 12h20M2 12a10 10 0 0 0 20 0M2 12a10 10 0 0 1 20 0"/></svg>
            <p>No new training data reports available.</p>
          </div>
        ) : (
          <div className="table-container">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Reported URL</th>
                  <th>AI Predicted</th>
                  <th>User Correction</th>
                  <th>Probability</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {feedback.map((f, i) => (
                  <tr key={i}>
                    <td className="url-cell" style={{maxWidth: '300px'}}>{f.url}</td>
                    <td>
                      <span className={`badge ${f.predicted_is_phishing ? 'phishing' : 'legitimate'}`}>
                        {f.predicted_is_phishing ? 'Phishing' : 'Safe'}
                      </span>
                    </td>
                    <td>
                      <span className={`badge ${f.actual_is_phishing ? 'phishing' : 'legitimate'}`}>
                        {f.actual_is_phishing ? 'Phishing' : 'Safe'}
                      </span>
                    </td>
                    <td>{Math.round(f.phishing_probability * 100)}%</td>
                    <td style={{color: 'var(--warning)', fontWeight: '700'}}>Pending</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};

export default TrainingCenter;