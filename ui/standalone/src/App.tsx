import React, { useState } from 'react';
import { Routes, Route, NavLink, Navigate, useNavigate } from 'react-router-dom';
import ContactsPage   from '../../pages/ContactsPage';
import ActivitiesPage from '../../pages/ActivitiesPage';
import PipelinePage   from '../../pages/PipelinePage';
import LeadsPage      from '../../pages/LeadsPage';
import Login          from './Login';

function useAuth() {
  const [authed, setAuthed] = useState(() => !!localStorage.getItem('access_token'));
  return { authed, login: () => setAuthed(true), logout: () => { localStorage.removeItem('access_token'); setAuthed(false); } };
}

const NAV_ITEMS = [
  { to: '/contacts',   label: 'Contacts'   },
  { to: '/activities', label: 'Activities' },
  { to: '/pipeline',   label: 'Pipeline'   },
  { to: '/leads',      label: 'Leads'      },
];

export default function App() {
  const { authed, login, logout } = useAuth();
  const navigate = useNavigate();

  if (!authed) {
    return <Login onLogin={() => { login(); navigate('/contacts'); }} />;
  }

  return (
    <div style={{ display: 'flex', minHeight: '100vh', fontFamily: 'sans-serif' }}>
      {/* Sidebar */}
      <nav style={sidebar}>
        <div style={{ fontWeight: 700, fontSize: 16, padding: '20px 16px 16px', borderBottom: '1px solid #e5e7eb' }}>
          CRM
        </div>
        {NAV_ITEMS.map(({ to, label }) => (
          <NavLink key={to} to={to} style={({ isActive }) => navLink(isActive)}>
            {label}
          </NavLink>
        ))}
        <button onClick={logout} style={logoutBtn}>Sign out</button>
      </nav>

      {/* Main content */}
      <main style={{ flex: 1, overflowY: 'auto' }}>
        <Routes>
          <Route path="/"            element={<Navigate to="/contacts" replace />} />
          <Route path="/contacts"    element={<ContactsPage />} />
          <Route path="/activities"  element={<ActivitiesPage />} />
          <Route path="/pipeline"    element={<PipelinePage />} />
          <Route path="/leads"       element={<LeadsPage />} />
        </Routes>
      </main>
    </div>
  );
}

const sidebar: React.CSSProperties = {
  width: 200, background: '#fff', borderRight: '1px solid #e5e7eb',
  display: 'flex', flexDirection: 'column',
};
const navLink = (isActive: boolean): React.CSSProperties => ({
  display: 'block', padding: '10px 16px', textDecoration: 'none', fontSize: 14,
  color: isActive ? '#2563eb' : '#374151',
  background: isActive ? '#eff6ff' : 'transparent',
  fontWeight: isActive ? 600 : 400,
});
const logoutBtn: React.CSSProperties = {
  marginTop: 'auto', margin: '8px', padding: '8px 12px', background: 'none',
  border: '1px solid #e5e7eb', borderRadius: 6, cursor: 'pointer', fontSize: 13, color: '#6b7280',
};
