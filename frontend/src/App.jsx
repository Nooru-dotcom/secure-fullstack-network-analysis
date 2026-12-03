import React, { useState, useEffect } from 'react';

// Every API response is {status, message, data}. A response that is not JSON
// (for example an Nginx 429 or 502 page) becomes an empty object.
const readJson = async (res) => {
  try {
    return await res.json();
  } catch {
    return {};
  }
};

export default function App() {
  const [currentUser, setCurrentUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [health, setHealth] = useState(null);
  const [activeTab, setActiveTab] = useState('records'); // 'records', 'new-record', 'audit', 'password'
  const [authMode, setAuthMode] = useState('login'); // 'login' or 'register'
  const [toast, setToast] = useState({ message: '', type: '' });

  // Rate-limiting probe state
  const [stressTesting, setStressTesting] = useState(false);
  const [stressLog, setStressLog] = useState([]);

  // Form states
  const [loginForm, setLoginForm] = useState({ username: '', password: '' });
  const [registerForm, setRegisterForm] = useState({ username: '', email: '', password: '' });
  const [passwordForm, setPasswordForm] = useState({ old_password: '', new_password: '' });
  const [records, setRecords] = useState([]);
  const [auditData, setAuditData] = useState(null);

  // New record form
  const [recordForm, setRecordForm] = useState({
    student_id: '',
    full_name: '',
    cnic: '',
    phone: '',
    department: 'Computer Science'
  });

  useEffect(() => {
    fetchHealth();
    checkAuth();
    const timer = setInterval(fetchHealth, 6000);
    return () => clearInterval(timer);
  }, []);

  const showToast = (message, type = 'success') => {
    setToast({ message, type });
    setTimeout(() => setToast({ message: '', type: '' }), 6000);
  };

  const fetchHealth = async () => {
    try {
      const res = await fetch('/api/v1/health');
      if (res.ok) {
        const body = await res.json();
        setHealth(body.data);
      }
    } catch {
      setHealth(prev => prev ? { ...prev, database_connected: false } : null);
    }
  };

  const checkAuth = async () => {
    try {
      const res = await fetch('/api/v1/auth/me');
      if (res.ok) {
        const body = await res.json();
        setCurrentUser(body.data);
        loadRecords();
      } else {
        setCurrentUser(null);
      }
    } catch {
      setCurrentUser(null);
    } finally {
      setLoading(false);
    }
  };

  const loadRecords = async () => {
    try {
      const res = await fetch('/api/v1/records');
      if (res.ok) {
        const body = await res.json();
        setRecords(body.data);
      }
    } catch (e) {
      console.error(e);
    }
  };

  const handleLogin = async (e) => {
    e.preventDefault();
    try {
      const res = await fetch('/api/v1/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(loginForm)
      });
      const data = await readJson(res);
      if (res.ok) {
        showToast(`Authenticated as ${data.data.username}. Session sealed in HttpOnly cookie.`, 'success');
        checkAuth();
      } else if (res.status === 429) {
        showToast('HTTP 429: Nginx Rate Limit Exceeded (5 req/min burst=3 triggered)!', 'error');
      } else {
        showToast(data.message || 'Authentication rejected.', 'error');
      }
    } catch {
      showToast('Connection to backend API failed.', 'error');
    }
  };

  const handleRegister = async (e) => {
    e.preventDefault();
    try {
      const res = await fetch('/api/v1/auth/register', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(registerForm)
      });
      const data = await readJson(res);
      if (res.ok) {
        showToast('Identity registered with Bcrypt hash. Please sign in.', 'success');
        setAuthMode('login');
      } else {
        showToast(data.message || 'Registration failed.', 'error');
      }
    } catch {
      showToast('Network error during registration.', 'error');
    }
  };

  const handleLogout = async () => {
    await fetch('/api/v1/auth/logout', { method: 'POST' });
    setCurrentUser(null);
    setAuditData(null);
    showToast('Secure session terminated.', 'success');
  };

  const handleCreateRecord = async (e) => {
    e.preventDefault();
    try {
      const res = await fetch('/api/v1/records', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(recordForm)
      });
      if (res.ok) {
        showToast('Sensitive fields encrypted with AES-256-GCM and stored at rest.', 'success');
        setRecordForm({ student_id: '', full_name: '', cnic: '', phone: '', department: 'Computer Science' });
        loadRecords();
        setActiveTab('records');
      } else {
        const err = await readJson(res);
        showToast(err.message || 'Failed to persist record.', 'error');
      }
    } catch {
      showToast('Error communicating with database.', 'error');
    }
  };

  const handleDeleteRecord = async (id) => {
    if (!window.confirm(`Permanently delete record ${id}?`)) return;
    try {
      const res = await fetch(`/api/v1/admin/records/${id}`, { method: 'DELETE' });
      const data = await readJson(res);
      if (res.ok) {
        showToast(data.message || 'Record deleted.', 'success');
        loadRecords();
      } else {
        showToast(data.message || `Delete failed (HTTP ${res.status}).`, 'error');
      }
    } catch {
      showToast('Network error during delete.', 'error');
    }
  };

  const fetchAdminAudit = async () => {
    try {
      const res = await fetch('/api/v1/admin/records/raw');
      if (res.status === 403) {
        showToast('HTTP 403 Forbidden: Administrator role required.', 'error');
        return;
      }
      if (res.ok) {
        const body = await res.json();
        setAuditData(body.data);
        setActiveTab('audit');
      }
    } catch {
      showToast('Could not access forensic audit endpoint.', 'error');
    }
  };

  const handleChangePassword = async (e) => {
    e.preventDefault();
    try {
      const res = await fetch('/api/v1/auth/password', {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(passwordForm)
      });
      const data = await readJson(res);
      if (res.ok) {
        showToast('Password updated with fresh Bcrypt hash!', 'success');
        setPasswordForm({ old_password: '', new_password: '' });
      } else {
        showToast(data.message || 'Password change failed.', 'error');
      }
    } catch {
      showToast('Network error during password change.', 'error');
    }
  };

  const triggerRateLimitStressTest = async () => {
    setStressTesting(true);
    setStressLog([]);
    const logs = [];
    for (let i = 1; i <= 8; i++) {
      try {
        const start = performance.now();
        const res = await fetch('/api/v1/auth/login', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ username: 'stress_probe', password: 'bad' })
        });
        const duration = Math.round(performance.now() - start);
        logs.push({ req: i, status: res.status, time: `${duration}ms` });
        setStressLog([...logs]);
      } catch {
        logs.push({ req: i, status: 'ERR', time: '-' });
        setStressLog([...logs]);
      }
    }
    setStressTesting(false);
  };

  return (
    <div className="selection-red">
      {/* Background Ambience */}
      <div className="canvas-bg">
        <div className="grid-overlay" />
        <div className="stars-canvas" />
      </div>

      {/* Fixed Top Navbar */}
      <nav className="navbar-fixed">
        <div className="navbar-pill">
          {/* Logo & Lab Brand */}
          <div className="brand-section">
            <div className="brand-diamond" />
            <span className="brand-title">
              SUPERDESIGN <span style={{ color: '#ef233c', fontSize: '0.8rem', fontFamily: 'JetBrains Mono' }}>// NETSEC</span>
            </span>
          </div>

          {/* Team Chips */}
          <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
            <span className="chip chip-zinc">
              TEAM: <span style={{ color: '#fff' }}>bscs24056</span> & <span style={{ color: '#fff' }}>bscs24088</span>
            </span>
            <span className="chip chip-red">
              192.168.56.0/24
            </span>
          </div>

          {/* Auth State */}
          <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
            {currentUser ? (
              <>
                <span className="chip chip-zinc" style={{ color: '#ffffff' }}>{currentUser.username}</span>
                <span className={`chip ${currentUser.role === 'admin' ? 'chip-red' : 'chip-green'}`}>
                  {currentUser.role}
                </span>
                <button onClick={handleLogout} className="btn-ghost" style={{ padding: '6px 14px', fontSize: '0.78rem' }}>
                  Disconnect
                </button>
              </>
            ) : (
              <>
                <button 
                  onClick={() => setAuthMode('login')} 
                  className="btn-ghost"
                  style={{ background: authMode === 'login' ? 'rgba(255,255,255,0.1)' : 'transparent' }}
                >
                  Sign In
                </button>
                <button 
                  onClick={() => setAuthMode('register')} 
                  className="btn-ghost"
                  style={{ background: authMode === 'register' ? 'rgba(255,255,255,0.1)' : 'transparent' }}
                >
                  Register
                </button>
              </>
            )}
          </div>
        </div>
      </nav>

      {/* Main Container */}
      <main className="app-container">
        {/* Toast Notification */}
        {toast.message && (
          <div className={`toast-bar ${toast.type === 'error' ? 'toast-error' : 'toast-success'}`}>
            <span>{toast.type === 'error' ? '⚡' : '🛡️'}</span>
            <span>{toast.message}</span>
          </div>
        )}

        {/* Hero Section */}
        <section className="hero-box">
          <div className="hero-pill-tag">
            <span className="pulse-red-dot" />
            <span>Three-Tier Micro-Segmented Defense Architecture</span>
          </div>

          <h1 className="hero-title">
            Design Intelligence for the <span>Future</span>
          </h1>

          <p className="hero-desc">
            Zero-trust infrastructure with Nginx reverse proxy rate-limiting, authenticated AES-256-GCM field encryption at rest, and host-bound database isolation.
          </p>
        </section>

        {/* Telemetry HUD Grid (4 Equal Bento Columns) */}
        <section className="hud-grid">
          <div className="hud-card">
            <div className="hud-header">
              <span className="hud-label">VM1 Ingress Proxy</span>
              <span style={{ width: '8px', height: '8px', borderRadius: '50%', background: '#ef233c', boxShadow: '0 0 8px #ef233c' }} />
            </div>
            <div className="hud-val">192.168.56.10:443</div>
            <div className="hud-sub">Nginx TLS 1.3 Termination + Rate Limit</div>
          </div>

          <div className="hud-card">
            <div className="hud-header">
              <span className="hud-label">VM2 Backend Host</span>
              <span style={{ width: '8px', height: '8px', borderRadius: '50%', background: '#3b82f6', boxShadow: '0 0 8px #3b82f6' }} />
            </div>
            <div className="hud-val">{health?.hostname || 'bscs24056-api'}</div>
            <div className="hud-sub">FastAPI Core ({health?.ip_address || '192.168.56.20'})</div>
          </div>

          <div className="hud-card">
            <div className="hud-header">
              <span className="hud-label">PostgreSQL Socket</span>
              <span style={{ width: '8px', height: '8px', borderRadius: '50%', background: health?.database_connected ? '#10b981' : '#ef4444', boxShadow: health?.database_connected ? '0 0 8px #10b981' : 'none' }} />
            </div>
            <div className="hud-val">127.0.0.1:5432</div>
            <div className="hud-sub">{health?.database_connected ? 'Localhost Socket Connected' : 'Disconnected'}</div>
          </div>

          <div className="hud-card">
            <div className="hud-header">
              <span className="hud-label">Cryptographic AEAD</span>
              <span style={{ width: '8px', height: '8px', borderRadius: '50%', background: '#8b5cf6', boxShadow: '0 0 8px #8b5cf6' }} />
            </div>
            <div className="hud-val">AES-256-GCM</div>
            <div className="hud-sub">Bcrypt Hashes + HttpOnly Cookie</div>
          </div>
        </section>

        {/* UNAUTHENTICATED STATE: Centered Clean Sign In Box */}
        {!currentUser && (
          <div className="auth-wrapper">
            <div className="noir-card">
              <div className="auth-header">
                <h3 className="auth-title">
                  {authMode === 'login' ? 'Authenticate Access' : 'Create Identity'}
                </h3>
                <span className="chip chip-red">
                  {authMode === 'login' ? 'COOKIE AUTH' : 'BCRYPT SALTED'}
                </span>
              </div>

              {authMode === 'login' ? (
                <form onSubmit={handleLogin}>
                  <div className="form-group">
                    <label className="form-label">Username</label>
                    <input 
                      type="text" 
                      required 
                      className="form-input" 
                      style={{ fontFamily: 'JetBrains Mono' }}
                      placeholder="e.g. admin or bscs24056"
                      value={loginForm.username}
                      onChange={(e) => setLoginForm({ ...loginForm, username: e.target.value })}
                    />
                  </div>

                  <div className="form-group">
                    <label className="form-label">Password</label>
                    <input 
                      type="password" 
                      required 
                      className="form-input"
                      placeholder="••••••••••••"
                      value={loginForm.password}
                      onChange={(e) => setLoginForm({ ...loginForm, password: e.target.value })}
                    />
                  </div>

                  <button type="submit" className="shiny-cta" style={{ marginTop: '10px' }}>
                    Establish Secure Session &rarr;
                  </button>
                </form>
              ) : (
                <form onSubmit={handleRegister}>
                  <div className="form-group">
                    <label className="form-label">Username</label>
                    <input 
                      type="text" 
                      required 
                      className="form-input"
                      value={registerForm.username}
                      onChange={(e) => setRegisterForm({ ...registerForm, username: e.target.value })}
                    />
                  </div>
                  <div className="form-group">
                    <label className="form-label">Email Address</label>
                    <input 
                      type="email" 
                      required 
                      className="form-input"
                      value={registerForm.email}
                      onChange={(e) => setRegisterForm({ ...registerForm, email: e.target.value })}
                    />
                  </div>
                  <div className="form-group">
                    <label className="form-label">Master Password (minimum 8 characters)</label>
                    <input 
                      type="password" 
                      required 
                      className="form-input"
                      value={registerForm.password}
                      onChange={(e) => setRegisterForm({ ...registerForm, password: e.target.value })}
                    />
                  </div>
                  <button type="submit" className="btn-red" style={{ marginTop: '10px' }}>
                    Commit Identity to Store
                  </button>
                </form>
              )}
            </div>

            {/* Rate Limit Stress Probe */}
            <div className="probe-box">
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px' }}>
                <div>
                  <div style={{ fontSize: '0.8rem', fontWeight: 700, color: '#ef233c', fontFamily: 'Manrope' }}>
                    ⚡ NGINX RATE-LIMIT TEST PROBE
                  </div>
                  <div style={{ fontSize: '0.72rem', color: '#71717a' }}>
                    Fires rapid burst requests to verify HTTP 429 response.
                  </div>
                </div>
                <button 
                  onClick={triggerRateLimitStressTest}
                  disabled={stressTesting}
                  className="btn-ghost"
                  style={{ fontSize: '0.74rem', padding: '6px 12px' }}
                >
                  {stressTesting ? 'Testing...' : 'Test 429'}
                </button>
              </div>

              {stressLog.length > 0 && (
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px', marginTop: '10px' }}>
                  {stressLog.map((log) => (
                    <span 
                      key={log.req}
                      className={`chip ${log.status === 429 ? 'chip-red' : 'chip-zinc'}`}
                      style={{ fontSize: '0.68rem' }}
                    >
                      #{log.req}: HTTP {log.status} ({log.time})
                    </span>
                  ))}
                </div>
              )}
            </div>
          </div>
        )}

        {/* AUTHENTICATED STATE: Dashboard Tabs & Views */}
        {currentUser && (
          <div>
            {/* Tab Bar */}
            <div className="tab-row">
              <button 
                onClick={() => setActiveTab('records')}
                className={`tab-btn ${activeTab === 'records' ? 'active' : ''}`}
              >
                STUDENT DIRECTORY
              </button>
              <button 
                onClick={() => setActiveTab('new-record')}
                className={`tab-btn ${activeTab === 'new-record' ? 'active' : ''}`}
              >
                ENCRYPTED INTAKE
              </button>
              {currentUser.role === 'admin' && (
                <button 
                  onClick={fetchAdminAudit}
                  className={`tab-btn ${activeTab === 'audit' ? 'active' : ''}`}
                >
                  DB FORENSICS (ADMIN)
                </button>
              )}
              <button 
                onClick={() => setActiveTab('password')}
                className={`tab-btn ${activeTab === 'password' ? 'active' : ''}`}
              >
                CREDENTIALS
              </button>
            </div>

            {/* TAB 1: Student Directory */}
            {activeTab === 'records' && (
              <div className="noir-card">
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '20px' }}>
                  <div>
                    <h3 style={{ fontFamily: 'Manrope', fontSize: '1.25rem', fontWeight: 800 }}>Stored Student Records</h3>
                    <p style={{ fontSize: '0.8rem', color: '#a1a1aa' }}>
                      Decrypted from AES-256-GCM ciphertexts by the backend. You see the records you submitted; an admin sees all.
                    </p>
                  </div>
                  <button onClick={loadRecords} className="btn-ghost">
                    Refresh Telemetry
                  </button>
                </div>

                <div className="table-wrap">
                  <table className="noir-table">
                    <thead>
                      <tr>
                        <th>Roll No</th>
                        <th>Student Name</th>
                        <th>National ID (Decrypted View)</th>
                        <th>Emergency Phone</th>
                        <th>Department</th>
                        <th>Submitted By</th>
                        {currentUser.role === 'admin' && <th>Admin</th>}
                      </tr>
                    </thead>
                    <tbody>
                      {records.length === 0 ? (
                        <tr>
                          <td colSpan={currentUser.role === 'admin' ? 7 : 6} style={{ textAlign: 'center', padding: '36px', color: '#71717a', fontFamily: 'JetBrains Mono', fontSize: '0.8rem' }}>
                            No records enrolled. Navigate to "Encrypted Intake" to submit.
                          </td>
                        </tr>
                      ) : (
                        records.map((r) => (
                          <tr key={r.id}>
                            <td style={{ fontFamily: 'JetBrains Mono', color: '#ef233c', fontWeight: 700 }}>{r.student_id}</td>
                            <td style={{ fontWeight: 600 }}>{r.full_name}</td>
                            <td><span className="chip chip-green">{r.cnic}</span></td>
                            <td><span className="chip chip-green">{r.phone}</span></td>
                            <td>{r.department}</td>
                            <td style={{ color: '#71717a', fontFamily: 'JetBrains Mono', fontSize: '0.78rem' }}>{r.submitted_by}</td>
                            {currentUser.role === 'admin' && (
                              <td>
                                <button onClick={() => handleDeleteRecord(r.id)} className="btn-ghost" style={{ fontSize: '0.74rem', padding: '4px 10px' }}>
                                  Delete
                                </button>
                              </td>
                            )}
                          </tr>
                        ))
                      )}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            {/* TAB 2: Encrypted Intake Form & Live Envelope Simulation */}
            {activeTab === 'new-record' && (
              <div className="intake-grid">
                <div className="noir-card">
                  <h3 style={{ fontFamily: 'Manrope', fontSize: '1.25rem', fontWeight: 800, marginBottom: '4px' }}>
                    Encrypted Record Intake
                  </h3>
                  <p style={{ fontSize: '0.8rem', color: '#a1a1aa', marginBottom: '20px' }}>
                    Sensitive fields are encrypted at rest with Galois/Counter Mode before being committed to PostgreSQL.
                  </p>

                  <form onSubmit={handleCreateRecord}>
                    <div className="form-group">
                      <label className="form-label">Student Roll Number</label>
                      <input 
                        type="text" 
                        required 
                        className="form-input" 
                        style={{ fontFamily: 'JetBrains Mono' }}
                        placeholder="e.g. bscs24056"
                        value={recordForm.student_id}
                        onChange={(e) => setRecordForm({ ...recordForm, student_id: e.target.value })}
                      />
                    </div>
                    <div className="form-group">
                      <label className="form-label">Full Student Name</label>
                      <input 
                        type="text" 
                        required 
                        className="form-input"
                        placeholder="e.g. Muhammad Ali"
                        value={recordForm.full_name}
                        onChange={(e) => setRecordForm({ ...recordForm, full_name: e.target.value })}
                      />
                    </div>
                    <div className="form-group">
                      <label className="form-label">National ID / CNIC (AES-256-GCM Encrypted)</label>
                      <input 
                        type="text" 
                        required 
                        className="form-input" 
                        style={{ fontFamily: 'JetBrains Mono' }}
                        placeholder="35201-1234567-1"
                        value={recordForm.cnic}
                        onChange={(e) => setRecordForm({ ...recordForm, cnic: e.target.value })}
                      />
                    </div>
                    <div className="form-group">
                      <label className="form-label">Emergency Phone (AES-256-GCM Encrypted)</label>
                      <input 
                        type="text" 
                        required 
                        className="form-input" 
                        style={{ fontFamily: 'JetBrains Mono' }}
                        placeholder="+92 300 1234567"
                        value={recordForm.phone}
                        onChange={(e) => setRecordForm({ ...recordForm, phone: e.target.value })}
                      />
                    </div>
                    <div className="form-group">
                      <label className="form-label">Department</label>
                      <select 
                        className="form-select"
                        value={recordForm.department}
                        onChange={(e) => setRecordForm({ ...recordForm, department: e.target.value })}
                      >
                        <option value="Computer Science">Computer Science</option>
                        <option value="Software Engineering">Software Engineering</option>
                        <option value="Information Security">Information Security</option>
                        <option value="Data Science">Data Science</option>
                      </select>
                    </div>

                    <button type="submit" className="shiny-cta" style={{ marginTop: '12px' }}>
                      Encrypt & Persist to Database &rarr;
                    </button>
                  </form>
                </div>

                {/* Live Cryptographic Envelope Simulation Panel */}
                <div className="noir-card" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
                  <div>
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '12px' }}>
                      <span style={{ fontFamily: 'Manrope', fontSize: '0.85rem', fontWeight: 800, color: '#ef233c', textTransform: 'uppercase' }}>
                        🔒 Live Cryptographic Envelope
                      </span>
                      <span className="chip chip-red">AEAD ACTIVE</span>
                    </div>

                    <p style={{ fontSize: '0.8rem', color: '#a1a1aa', marginBottom: '20px' }}>
                      Visualizing packet and at-rest data transformations across the three tiers:
                    </p>

                    <div className="envelope-item">
                      <div className="envelope-tag">Hop 1: Client to VM1 (HTTPS)</div>
                      <div style={{ fontFamily: 'JetBrains Mono', fontSize: '0.82rem', color: '#ffffff' }}>
                        TLSv1.3 Ephemeral Diffie-Hellman Key Exchange (Forward Secrecy)
                      </div>
                    </div>

                    <div className="envelope-item" style={{ borderColor: 'rgba(239, 35, 60, 0.3)' }}>
                      <div className="envelope-tag" style={{ color: '#ef233c' }}>Storage at Rest on VM2:</div>
                      <div style={{ fontFamily: 'JetBrains Mono', fontSize: '0.82rem', color: '#ff8594', wordBreak: 'break-all' }}>
                        {recordForm.cnic ? (
                          `b64_iv_tag_gcm(IV[12B] + CT[${recordForm.cnic.length}B] + TAG[16B])`
                        ) : (
                          'Enter CNIC above to inspect cipher envelope payload'
                        )}
                      </div>
                    </div>

                    <div className="envelope-item">
                      <div className="envelope-tag">Database Port Protection:</div>
                      <div style={{ fontSize: '0.82rem', color: '#a1a1aa' }}>
                        PostgreSQL strictly rejects foreign IP frames via local loopback binding (127.0.0.1) and UFW default deny incoming.
                      </div>
                    </div>
                  </div>

                  <div style={{ borderTop: '1px solid rgba(255,255,255,0.06)', paddingTop: '16px', fontSize: '0.75rem', color: '#71717a', display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <span style={{ width: '8px', height: '8px', borderRadius: '50%', background: '#10b981' }} />
                    Protected under Principle of Least Privilege
                  </div>
                </div>
              </div>
            )}

            {/* TAB 3: Admin Forensic Inspection */}
            {activeTab === 'audit' && auditData && (
              <div className="noir-card">
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '20px' }}>
                  <div>
                    <h3 style={{ fontFamily: 'Manrope', fontSize: '1.25rem', fontWeight: 800 }}>Admin Forensic Database Inspection</h3>
                    <p style={{ fontSize: '0.8rem', color: '#a1a1aa' }}>
                      Demonstrating <strong>Encryption-at-Rest</strong>: raw database strings inspected without decrypting.
                    </p>
                  </div>
                  <span className="chip chip-red">ROOT AUDIT PRIVILEGE</span>
                </div>

                <div style={{ marginBottom: '24px' }}>
                  <div style={{ fontSize: '0.76rem', fontWeight: 700, color: '#ef233c', fontFamily: 'JetBrains Mono', marginBottom: '8px', textTransform: 'uppercase' }}>
                    Table: student_records (Raw AES-256-GCM Ciphertext)
                  </div>
                  <div className="table-wrap">
                    <table className="noir-table">
                      <thead>
                        <tr>
                          <th>ID</th>
                          <th>Student</th>
                          <th>Raw Encrypted CNIC Column (IV + Ciphertext + Tag)</th>
                          <th>Raw Encrypted Phone Column</th>
                        </tr>
                      </thead>
                      <tbody>
                        {auditData.database_storage_audit.map((row) => (
                          <tr key={row.id}>
                            <td style={{ fontFamily: 'JetBrains Mono', color: '#71717a' }}>{row.id}</td>
                            <td style={{ fontWeight: 700, color: '#ffffff' }}>{row.student_id}</td>
                            <td style={{ fontFamily: 'JetBrains Mono', fontSize: '0.76rem', color: '#ff6b7d', wordBreak: 'break-all', maxWidth: '300px' }}>
                              {row.encrypted_cnic_in_db}
                            </td>
                            <td style={{ fontFamily: 'JetBrains Mono', fontSize: '0.76rem', color: '#ff6b7d', wordBreak: 'break-all', maxWidth: '300px' }}>
                              {row.encrypted_phone_in_db}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>

                <div>
                  <div style={{ fontSize: '0.76rem', fontWeight: 700, color: '#f59e0b', fontFamily: 'JetBrains Mono', marginBottom: '8px', textTransform: 'uppercase' }}>
                    Table: users (Raw Bcrypt Hashes)
                  </div>
                  <div className="table-wrap">
                    <table className="noir-table">
                      <thead>
                        <tr>
                          <th>Username</th>
                          <th>Role</th>
                          <th>Stored Bcrypt Password Hash (redacted by the API)</th>
                        </tr>
                      </thead>
                      <tbody>
                        {auditData.users_credential_storage_audit.map((u, i) => (
                          <tr key={i}>
                            <td style={{ fontWeight: 700, color: '#ffffff' }}>{u.username}</td>
                            <td>
                              <span className={`chip ${u.role === 'admin' ? 'chip-red' : 'chip-green'}`}>
                                {u.role}
                              </span>
                            </td>
                            <td style={{ fontFamily: 'JetBrains Mono', fontSize: '0.76rem', color: '#fcd34d', wordBreak: 'break-all' }}>
                              {u.bcrypt_hash_in_db}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              </div>
            )}

            {/* TAB 4: Password Management */}
            {activeTab === 'password' && (
              <div className="auth-wrapper">
                <div className="noir-card">
                  <h3 style={{ fontFamily: 'Manrope', fontSize: '1.25rem', fontWeight: 800, marginBottom: '4px' }}>
                    Update Master Credentials
                  </h3>
                  <p style={{ fontSize: '0.8rem', color: '#a1a1aa', marginBottom: '20px' }}>
                    Modifies your account record and generates a fresh Bcrypt salt.
                  </p>

                  <form onSubmit={handleChangePassword}>
                    <div className="form-group">
                      <label className="form-label">Current Password</label>
                      <input 
                        type="password" 
                        required 
                        className="form-input"
                        value={passwordForm.old_password}
                        onChange={(e) => setPasswordForm({ ...passwordForm, old_password: e.target.value })}
                      />
                    </div>
                    <div className="form-group">
                      <label className="form-label">New Password (minimum 8 characters)</label>
                      <input 
                        type="password" 
                        required 
                        className="form-input"
                        value={passwordForm.new_password}
                        onChange={(e) => setPasswordForm({ ...passwordForm, new_password: e.target.value })}
                      />
                    </div>
                    <button type="submit" className="btn-red" style={{ marginTop: '10px' }}>
                      Update Password Hash
                    </button>
                  </form>
                </div>
              </div>
            )}
          </div>
        )}

        {/* Footer */}
        <footer className="footer-wrap">
          <div>
            Project 01 &bull; Team: <span style={{ color: '#fff' }}>bscs24056</span> & <span style={{ color: '#fff' }}>bscs24088</span>
          </div>
          <div>
            Network Subnet: <span style={{ color: '#ef233c' }}>192.168.56.0/24</span>
          </div>
        </footer>
      </main>
    </div>
  );
}
