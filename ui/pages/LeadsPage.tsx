import React, { useEffect, useState } from "react";
import { crmApi } from "../api";

const STAGE_COLORS: Record<string, string> = {
  new: "#3b82f6", contacted: "#f59e0b", qualified: "#8b5cf6",
  converted: "#16a34a", disqualified: "#6b7280",
};

export default function LeadsPage() {
  const [leads, setLeads]       = useState<any[]>([]);
  const [loading, setLoading]   = useState(true);
  const [filter, setFilter]     = useState("");
  const [showForm, setShowForm] = useState(false);
  const [form, setForm]         = useState({ name: "", email: "", phone: "", company: "", source: "other", score: "0" });

  const load = () => {
    setLoading(true);
    crmApi.leads.list(filter || undefined).then(setLeads).finally(() => setLoading(false));
  };

  useEffect(load, [filter]);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    await crmApi.leads.create({ ...form, score: Number(form.score) });
    setForm({ name: "", email: "", phone: "", company: "", source: "other", score: "0" });
    setShowForm(false);
    load();
  };

  const advance = async (lead: any) => {
    const stages = ["new", "contacted", "qualified"];
    const idx    = stages.indexOf(lead.stage);
    if (idx === -1 || idx === stages.length - 1) return;
    await crmApi.leads.update(lead.id, { stage: stages[idx + 1] });
    load();
  };

  const disqualify = async (id: number) => {
    const reason = prompt("Disqualification reason:");
    if (!reason) return;
    await crmApi.leads.update(id, { stage: "disqualified", disqualified_reason: reason });
    load();
  };

  return (
    <div style={{ padding: "24px", fontFamily: "sans-serif" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
        <h2 style={{ margin: 0 }}>Leads</h2>
        <div style={{ display: "flex", gap: 8 }}>
          <select value={filter} onChange={e => setFilter(e.target.value)} style={selectStyle}>
            <option value="">All stages</option>
            {["new", "contacted", "qualified", "converted", "disqualified"].map(s => (
              <option key={s} value={s}>{s}</option>
            ))}
          </select>
          <button onClick={() => setShowForm(v => !v)} style={btnStyle("#2563eb")}>
            {showForm ? "Cancel" : "+ New Lead"}
          </button>
        </div>
      </div>

      {showForm && (
        <form onSubmit={handleCreate} style={formStyle}>
          {(["name", "email", "phone", "company"] as const).map(f => (
            <input key={f} required={f === "name"} placeholder={f.charAt(0).toUpperCase() + f.slice(1)}
              value={(form as any)[f]} onChange={e => setForm(v => ({ ...v, [f]: e.target.value }))}
              style={inputStyle} />
          ))}
          <select value={form.source} onChange={e => setForm(v => ({ ...v, source: e.target.value }))} style={selectStyle}>
            {["web", "referral", "cold", "event", "import", "other"].map(s => (
              <option key={s} value={s}>{s}</option>
            ))}
          </select>
          <input type="number" placeholder="Score" min={0} max={100} value={form.score}
            onChange={e => setForm(v => ({ ...v, score: e.target.value }))}
            style={{ ...inputStyle, flex: "0 1 80px" }} />
          <button type="submit" style={btnStyle("#16a34a")}>Save</button>
        </form>
      )}

      {loading && <p>Loading…</p>}
      {!loading && leads.length === 0 && <p style={{ color: "#6b7280" }}>No leads.</p>}

      <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
        {leads.map(l => (
          <div key={l.id} style={cardStyle}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start" }}>
              <div>
                <strong>{l.name}</strong>
                {l.company && <span style={{ marginLeft: 8, color: "#6b7280", fontSize: 13 }}>{l.company}</span>}
                <div style={{ fontSize: 12, color: "#6b7280", marginTop: 2 }}>{l.email} {l.phone}</div>
              </div>
              <div style={{ display: "flex", gap: 6, alignItems: "center" }}>
                <span style={{ fontSize: 11, padding: "2px 8px", borderRadius: 12,
                  background: (STAGE_COLORS[l.stage] ?? "#6b7280") + "22",
                  color: STAGE_COLORS[l.stage] ?? "#6b7280" }}>
                  {l.stage}
                </span>
                <span style={{ fontSize: 11, color: "#6b7280" }}>score: {l.score}</span>
                {!["converted", "disqualified"].includes(l.stage) && (
                  <>
                    <button onClick={() => advance(l)} style={btnStyle("#8b5cf6", true)}>Advance</button>
                    <button onClick={() => disqualify(l.id)} style={btnStyle("#6b7280", true)}>Disqualify</button>
                  </>
                )}
              </div>
            </div>
            {l.disqualified_reason && (
              <div style={{ fontSize: 12, color: "#6b7280", marginTop: 4 }}>Reason: {l.disqualified_reason}</div>
            )}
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
  flex: "1 1 160px", padding: "8px 12px", border: "1px solid #d1d5db", borderRadius: 6, fontSize: 14,
};
const selectStyle: React.CSSProperties = { padding: "7px 10px", borderRadius: 6, border: "1px solid #d1d5db", fontSize: 13 };
const cardStyle: React.CSSProperties = { padding: 14, background: "#fff", borderRadius: 8, border: "1px solid #e5e7eb" };
