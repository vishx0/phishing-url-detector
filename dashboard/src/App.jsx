import React, { useState, useEffect } from 'react';
import './styles/App.css';
import URLChecker from './components/URLChecker';
import History from './components/History';
import Statistics from './components/Statistics';
import ScanLog from './components/ScanLog';
import TrainingCenter from './components/TrainingCenter';
import Login from './components/Login';

function App() {
  const [auth, setAuth] = useState(null); // { token, role, full_name }
  const [history, setHistory] = useState([]);
  const [currentView, setCurrentView] = useState('dashboard');
  const [isDarkMode, setIsDarkMode] = useState(false);

  useEffect(() => {
    // Check for saved session
    const savedAuth = localStorage.getItem('phishguard_auth');
    if (savedAuth) {
      setAuth(JSON.parse(savedAuth));
    }

    if (isDarkMode) {
      document.body.classList.add('dark-mode');
    } else {
      document.body.classList.remove('dark-mode');
    }
  }, [isDarkMode]);

  const handleLogin = (authData) => {
    setAuth(authData);
    localStorage.setItem('phishguard_auth', JSON.stringify(authData));
  };

  const handleLogout = () => {
    setAuth(null);
    localStorage.removeItem('phishguard_auth');
    setCurrentView('dashboard');
  };

  const addToHistory = (result) => {
    setHistory(prev => [result, ...prev.slice(0, 49)]); // Keep last 50 results
  };

  if (!auth) {
    return <Login onLogin={handleLogin} />;
  }

  const userInitials = auth.full_name
    .split(' ')
    .map(n => n[0])
    .join('')
    .toUpperCase();

  return (
    <div className={`dashboard-container ${isDarkMode ? 'dark-mode' : ''}`}>
      <aside className="sidebar">
        <div className="sidebar-brand">
          <div className="brand-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
          </div>
          <div className="brand-text">
            <span>Phish</span>Guard
          </div>
        </div>
        
        <nav className="sidebar-nav">
          <div 
            className={`nav-item ${currentView === 'dashboard' ? 'active' : ''}`}
            onClick={() => setCurrentView('dashboard')}
          >
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><rect x="3" y="3" width="18" height="18" rx="2" ry="2"/><line x1="3" y1="9" x2="21" y2="9"/><line x1="9" y1="21" x2="9" y2="9"/></svg>
            Dashboard
          </div>
          
          {auth.role === 'admin' && (
            <>
              <div 
                className={`nav-item ${currentView === 'scanlog' ? 'active' : ''}`}
                onClick={() => setCurrentView('scanlog')}
              >
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/><polyline points="10 9 9 9 8 9"/></svg>
                Full Scan Log
              </div>
              <div 
                className={`nav-item ${currentView === 'training' ? 'active' : ''}`}
                onClick={() => setCurrentView('training')}
              >
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M12 2v8m0 0l-3-3m3 3l3-3M2 12h20M2 12a10 10 0 0 0 20 0M2 12a10 10 0 0 1 20 0"/></svg>
                Training Center
              </div>
            </>
          )}

          {auth.role === 'admin' && (
            <>
              <div className="nav-section-title">Security State</div>
              <Statistics history={history} />
            </>
          )}
          
          <div className="nav-section-title">System</div>
          <div className="extension-widget">
            <div className="widget-header">
              <span className="pulse-dot"></span>
              Browser Extension
            </div>
            <div className="widget-status">ACTIVE & SYNCED</div>
          </div>

          <div className="theme-toggle" onClick={() => setIsDarkMode(!isDarkMode)}>
            {isDarkMode ? (
              <><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="12" cy="12" r="5"/><line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/><line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/></svg> Light Mode</>
            ) : (
              <><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg> Dark Mode</>
            )}
          </div>
          
          <div className="nav-item logout-btn" onClick={handleLogout} style={{marginTop: 'auto', color: 'var(--danger)'}}>
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/></svg>
            Sign Out
          </div>
        </nav>

        <div className="sidebar-footer" style={{paddingTop: '20px'}}>
          <div className="version-tag">v2.1.0-pro</div>
        </div>
      </aside>
      
      <main className="main-content">
        <header className="top-bar">
          <div className="top-bar-title">
            <h2>
              {currentView === 'dashboard' ? 'Threat Analysis Overview' : 
               currentView === 'scanlog' ? 'Advanced Scan History' : 
               'AI Training Center'}
            </h2>
            <p>
              {currentView === 'dashboard' ? 'Real-time machine learning URL validation' : 
               currentView === 'scanlog' ? 'Manage and filter past security events' : 
               'Review user reports and evolve the neural network'}
            </p>
          </div>
          <div className="user-profile">
            <div className="user-info" style={{textAlign:'right', marginRight:'12px'}}>
              <div style={{fontWeight:'700', fontSize:'0.9rem'}}>{auth.full_name}</div>
              <div style={{fontSize:'0.75rem', color:'var(--text-muted)', textTransform:'capitalize'}}>{auth.role} Access</div>
            </div>
            <div className="avatar">{userInitials}</div>
          </div>
        </header>

        {currentView === 'dashboard' ? (
          <div className="content-grid">
            <section className="main-action-area">
              <URLChecker onCheck={addToHistory} token={auth.access_token} />
            </section>
            
            <section className="side-action-area">
              <div className="panel-header">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
                <h3>Recent Activity</h3>
              </div>
              <History history={history} />
              {history.length > 5 && auth.role === 'admin' && (
                <button className="view-all-btn" onClick={() => setCurrentView('scanlog')}>View Full Log</button>
              )}
            </section>
          </div>
        ) : currentView === 'scanlog' ? (
          <ScanLog history={history} onBack={() => setCurrentView('dashboard')} />
        ) : (
          <TrainingCenter token={auth.access_token} />
        )}
      </main>
    </div>
  );
}

export default App;