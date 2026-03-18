import React, { useEffect, useState } from "react";
import { crmApi } from "../api";

const STATUS_COLORS: Record<string, string> = {
  pending: "#f59e0b", completed: "#16a34a", cancelled: "#6b7280",
};

export default function ActivitiesPage() {
  const [items, setItems]       = useState<any[]>([]);
  const [loading, setLoading]   = useState(true);
  const [filter, setFilter]     = useState<string>("");
  const [overdue, setOverdue]   = useState(false);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm]         = useState({ type: "task", title: "", due_date: "", description: "" });

  const load = () => {
    setLoading(true);
    crmApi.activities.list({ status: filter || undefined, overdue: overdue || undefined })
      .then(setItems).finally(() => setLoading(false));
  };

  useEffect(load, [filter, overdue]);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    await crmApi.activities.create(form);
    setForm({ type: "task", title: "", due_date: "", description: "" });
    setShowForm(false);
    load();
  };

  const complete = async (id: number) => {
    await crmApi.activities.update(id, { status: "completed", completed_at: new Date().toISOString() });
    load();
  };

  return (
    <div style={{ padding: "24px", fontFamily: "sans-serif" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
        <h2 style={{ margin: 0 }}>Activities</h2>
        <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
          <label style={{ fontSize: 13, display: "flex", gap: 4, alignItems: "center" }}>
            <input type="checkbox" checked={overdue} onChange={e => setOverdue(e.target.checked)} /> Overdue only
          </label>
          <select value={filter} onChange={e => setFilter(e.target.value)} style={selectStyle}>
            <option value="">All statuses</option>
            <option value="pending">Pending</option>
            <option value="completed">Completed</option>
            <option value="cancelled">Cancelled</option>
          </select>
          <button onClick={() => setShowForm(v => !v)} style={btnStyle("#2563eb")}>
            {showForm ? "Cancel" : "+ New"}
          </button>
        </div>
      </div>

      {showForm && (
        <form onSubmit={handleCreate} style={formStyle}>
          <select value={form.type} onChange={e => setForm(v => ({ ...v, type: e.target.value }))} style={inputStyle}>
            {["task", "call", "meeting", "email"].map(t => <option key={t} value={t}>{t}</option>)}
          </select>
          <input required placeholder="Title" value={form.title}
            onChange={e => setForm(v => ({ ...v, title: e.target.value }))} style={inputStyle} />
          <input type="datetime-local" value={form.due_date}
            onChange={e => setForm(v => ({ ...v, due_date: e.target.value }))} style={inputStyle} />
          <button type="submit" style={btnStyle("#16a34a")}>Save</button>
        </form>
      )}

      {loading && <p>Loading…</p>}
      {!loading && items.length === 0 && <p style={{ color: "#6b7280" }}>No activities.</p>}

      <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
        {items.map(a => (
          <div key={a.id} style={cardStyle}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start" }}>
              <div>
                <span style={{ fontSize: 11, color: "#6b7280", textTransform: "uppercase", marginRight: 8 }}>{a.type}</span>
                <strong>{a.title}</strong>
              </div>
              <div style={{ display: "flex", gap: 6, alignItems: "center" }}>
                <span style={{ fontSize: 11, padding: "2px 8px", borderRadius: 12, background: STATUS_COLORS[a.status] + "22", color: STATUS_COLORS[a.status] }}>
                  {a.status}
                </span>
                {a.status === "pending" && (
                  <button onClick={() => complete(a.id)} style={btnStyle("#16a34a", true)}>Complete</button>
                )}
              </div>
            </div>
            {a.due_date && <div style={{ fontSize: 12, color: "#6b7280", marginTop: 4 }}>Due: {new Date(a.due_date).toLocaleString()}</div>}
          </div>
        ))}
      </div>
    </div>
  );
}

const btnStyle = (bg: string, small = false): React.CSSProperties => ({
  background: bg, color: "#fff", border: "none", borderRadius: 6,
  padding: small ? "3px 10px" : "8px 14px", cursor: "pointer", fontSize: small ? 12 : 14,
});
const formStyle: React.CSSProperties = {
  display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 16,
  padding: 16, background: "#f9fafb", borderRadius: 8, border: "1px solid #e5e7eb",
};
const inputStyle: React.CSSProperties = {
  flex: "1 1 180px", padding: "8px 12px", border: "1px solid #d1d5db", borderRadius: 6, fontSize: 14,
};
const selectStyle: React.CSSProperties = { padding: "7px 10px", borderRadius: 6, border: "1px solid #d1d5db", fontSize: 13 };
const cardStyle: React.CSSProperties = { padding: 14, background: "#fff", borderRadius: 8, border: "1px solid #e5e7eb" };
