import React, { useEffect, useState } from "react";
import { crmApi } from "../api";

export default function ContactsPage() {
  const [contacts, setContacts] = useState<any[]>([]);
  const [loading, setLoading]   = useState(true);
  const [error, setError]       = useState<string | null>(null);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm]         = useState({ name: "", email: "", phone: "", role: "", client_id: "" });

  const load = () => {
    setLoading(true);
    crmApi.contacts.list().then(setContacts).catch(e => setError(String(e))).finally(() => setLoading(false));
  };

  useEffect(load, []);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    await crmApi.contacts.create({ ...form, client_id: form.client_id ? Number(form.client_id) : null });
    setForm({ name: "", email: "", phone: "", role: "", client_id: "" });
    setShowForm(false);
    load();
  };

  const handleDelete = async (id: number) => {
    if (!confirm("Delete this contact?")) return;
    await crmApi.contacts.delete(id);
    load();
  };

  return (
    <div style={{ padding: "24px", fontFamily: "sans-serif" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
        <h2 style={{ margin: 0 }}>Contacts</h2>
        <button onClick={() => setShowForm(v => !v)} style={btnStyle("#2563eb")}>
          {showForm ? "Cancel" : "+ New Contact"}
        </button>
      </div>

      {showForm && (
        <form onSubmit={handleCreate} style={formStyle}>
          {(["name", "email", "phone", "role"] as const).map(f => (
            <input key={f} required={f === "name"} placeholder={f.charAt(0).toUpperCase() + f.slice(1)}
              value={(form as any)[f]} onChange={e => setForm(v => ({ ...v, [f]: e.target.value }))}
              style={inputStyle} />
          ))}
          <button type="submit" style={btnStyle("#16a34a")}>Save</button>
        </form>
      )}

      {loading && <p>Loading…</p>}
      {error   && <p style={{ color: "red" }}>{error}</p>}
      {!loading && !error && contacts.length === 0 && <p style={{ color: "#6b7280" }}>No contacts yet.</p>}

      <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 14 }}>
        <tbody>
          {contacts.map(c => (
            <tr key={c.id} style={{ borderBottom: "1px solid #f3f4f6" }}>
              <td style={tdStyle}><strong>{c.name}</strong></td>
              <td style={tdStyle}>{c.email}</td>
              <td style={tdStyle}>{c.phone}</td>
              <td style={tdStyle}>{c.role}</td>
              <td style={{ ...tdStyle, textAlign: "right" }}>
                <button onClick={() => handleDelete(c.id)} style={btnStyle("#dc2626", true)}>Delete</button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

const btnStyle = (bg: string, small = false): React.CSSProperties => ({
  background: bg, color: "#fff", border: "none", borderRadius: 6,
  padding: small ? "4px 10px" : "8px 16px", cursor: "pointer", fontSize: small ? 12 : 14,
});
const formStyle: React.CSSProperties = {
  display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 20,
  padding: 16, background: "#f9fafb", borderRadius: 8, border: "1px solid #e5e7eb",
};
const inputStyle: React.CSSProperties = {
  flex: "1 1 160px", padding: "8px 12px", border: "1px solid #d1d5db", borderRadius: 6, fontSize: 14,
};
const tdStyle: React.CSSProperties = { padding: "10px 8px", color: "#374151" };
