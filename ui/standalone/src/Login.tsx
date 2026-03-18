import React, { useState } from 'react';

export default function Login({ onLogin }: { onLogin: () => void }) {
  const [email, setEmail]       = useState('');
  const [password, setPassword] = useState('');
  const [error, setError]       = useState('');
  const [loading, setLoading]   = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const body = new URLSearchParams({ username: email, password });
      const res  = await fetch('/api/v1/crm/auth/token', { method: 'POST', body });
      if (!res.ok) {
        setError('Invalid email or password');
        return;
      }
      const { access_token } = await res.json();
      localStorage.setItem('access_token', access_token);
      onLogin();
    } catch {
      setError('Could not reach the server');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={outer}>
      <form onSubmit={handleSubmit} style={card}>
        <h2 style={{ margin: '0 0 20px', fontSize: 22 }}>CRM — Sign in</h2>

        {error && <p style={{ color: '#dc2626', fontSize: 13, margin: '0 0 12px' }}>{error}</p>}

        <label style={lbl}>Email</label>
        <input
          type="email" required autoFocus
          value={email} onChange={e => setEmail(e.target.value)}
          style={inp}
        />

        <label style={{ ...lbl, marginTop: 12 }}>Password</label>
        <input
          type="password" required
          value={password} onChange={e => setPassword(e.target.value)}
          style={inp}
        />

        <button type="submit" disabled={loading} style={btn}>
          {loading ? 'Signing in…' : 'Sign in'}
        </button>
      </form>
    </div>
  );
}

const outer: React.CSSProperties = {
  minHeight: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center',
  background: '#f3f4f6',
};
const card: React.CSSProperties = {
  background: '#fff', padding: 32, borderRadius: 12, border: '1px solid #e5e7eb',
  width: '100%', maxWidth: 360, display: 'flex', flexDirection: 'column',
};
const lbl: React.CSSProperties  = { fontSize: 13, fontWeight: 500, marginBottom: 4 };
const inp: React.CSSProperties  = {
  padding: '8px 12px', border: '1px solid #d1d5db', borderRadius: 6, fontSize: 14, width: '100%',
  boxSizing: 'border-box',
};
const btn: React.CSSProperties  = {
  marginTop: 20, padding: '10px 0', background: '#2563eb', color: '#fff', border: 'none',
  borderRadius: 6, fontSize: 14, cursor: 'pointer', fontWeight: 500,
};
