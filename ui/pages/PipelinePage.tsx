import React, { useEffect, useState } from "react";
import { crmApi } from "../api";

export default function PipelinePage() {
  const [summary, setSummary]   = useState<any>(null);
  const [loading, setLoading]   = useState(true);
  const [showDeal, setShowDeal] = useState(false);
  const [dealForm, setDealForm] = useState({ title: "", value: "", stage_id: "", currency: "USD" });

  const load = () => {
    setLoading(true);
    crmApi.pipeline.summary().then(setSummary).finally(() => setLoading(false));
  };

  useEffect(load, []);

  const handleCreateDeal = async (e: React.FormEvent) => {
    e.preventDefault();
    await crmApi.pipeline.createDeal({
      ...dealForm,
      value:    dealForm.value    ? Number(dealForm.value)    : null,
      stage_id: dealForm.stage_id ? Number(dealForm.stage_id) : null,
    });
    setShowDeal(false);
    setDealForm({ title: "", value: "", stage_id: "", currency: "USD" });
    load();
  };

  const moveDeal = async (dealId: number, stageId: number) => {
    await crmApi.pipeline.updateDeal(dealId, { stage_id: stageId });
    load();
  };

  if (loading) return <div style={{ padding: 24 }}>Loading…</div>;

  return (
    <div style={{ padding: "24px", fontFamily: "sans-serif" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
        <div>
          <h2 style={{ margin: 0 }}>Pipeline</h2>
          {summary && (
            <p style={{ margin: "4px 0 0", color: "#6b7280", fontSize: 13 }}>
              {summary.total_open} open deals · ${summary.total_value.toLocaleString()} total value
            </p>
          )}
        </div>
        <button onClick={() => setShowDeal(v => !v)} style={btnStyle("#2563eb")}>
          {showDeal ? "Cancel" : "+ New Deal"}
        </button>
      </div>

      {showDeal && summary && (
        <form onSubmit={handleCreateDeal} style={formStyle}>
          <input required placeholder="Deal title" value={dealForm.title}
            onChange={e => setDealForm(v => ({ ...v, title: e.target.value }))} style={inputStyle} />
          <input type="number" placeholder="Value" value={dealForm.value}
            onChange={e => setDealForm(v => ({ ...v, value: e.target.value }))} style={{ ...inputStyle, flex: "0 1 120px" }} />
          <select value={dealForm.stage_id} onChange={e => setDealForm(v => ({ ...v, stage_id: e.target.value }))} style={selectStyle}>
            <option value="">No stage</option>
            {summary.stages.map((g: any) => (
              <option key={g.stage.id} value={g.stage.id}>{g.stage.name}</option>
            ))}
          </select>
          <button type="submit" style={btnStyle("#16a34a")}>Save</button>
        </form>
      )}

      {/* Kanban columns */}
      <div style={{ display: "flex", gap: 12, overflowX: "auto", paddingBottom: 8 }}>

        {/* Unassigned column — deals created without a stage */}
        {summary?.unassigned_deals?.length > 0 && (
          <div style={columnStyle}>
            <div style={{ fontWeight: 600, marginBottom: 8, fontSize: 13, color: "#6b7280" }}>
              Unassigned
              <span style={{ marginLeft: 8, fontSize: 11 }}>
                ({summary.unassigned_deals.length})
              </span>
            </div>
            {summary.unassigned_deals.map((deal: any) => (
              <div key={deal.id} style={dealCard}>
                <div style={{ fontWeight: 500, fontSize: 13 }}>{deal.title}</div>
                {deal.value && <div style={{ fontSize: 12, color: "#16a34a", marginTop: 2 }}>${deal.value.toLocaleString()}</div>}
                <div style={{ display: "flex", gap: 4, marginTop: 6, flexWrap: "wrap" }}>
                  {summary.stages.map((g: any) => (
                    <button key={g.stage.id} onClick={() => moveDeal(deal.id, g.stage.id)} style={moveBtn}>
                      → {g.stage.name}
                    </button>
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}

        {summary?.stages?.map((group: any) => (
          <div key={group.stage.id} style={columnStyle}>
            <div style={{ fontWeight: 600, marginBottom: 8, fontSize: 13 }}>
              {group.stage.name}
              <span style={{ marginLeft: 8, fontSize: 11, color: "#6b7280" }}>
                ({group.deals.length}) ${group.total_value.toLocaleString()}
              </span>
            </div>
            {group.deals.map((deal: any) => (
              <div key={deal.id} style={dealCard}>
                <div style={{ fontWeight: 500, fontSize: 13 }}>{deal.title}</div>
                {deal.value && <div style={{ fontSize: 12, color: "#16a34a", marginTop: 2 }}>${deal.value.toLocaleString()}</div>}
                <div style={{ display: "flex", gap: 4, marginTop: 6, flexWrap: "wrap" }}>
                  {summary.stages.filter((g: any) => g.stage.id !== group.stage.id).map((g: any) => (
                    <button key={g.stage.id} onClick={() => moveDeal(deal.id, g.stage.id)} style={moveBtn}>
                      → {g.stage.name}
                    </button>
                  ))}
                </div>
              </div>
            ))}
          </div>
        ))}
      </div>
    </div>
  );
}

const btnStyle = (bg: string): React.CSSProperties => ({
  background: bg, color: "#fff", border: "none", borderRadius: 6, padding: "8px 14px", cursor: "pointer", fontSize: 14,
});
const formStyle: React.CSSProperties = {
  display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 16,
  padding: 16, background: "#f9fafb", borderRadius: 8, border: "1px solid #e5e7eb",
};
const inputStyle: React.CSSProperties = {
  flex: "1 1 180px", padding: "8px 12px", border: "1px solid #d1d5db", borderRadius: 6, fontSize: 14,
};
const selectStyle: React.CSSProperties = { padding: "8px 10px", borderRadius: 6, border: "1px solid #d1d5db", fontSize: 14 };
const columnStyle: React.CSSProperties = {
  minWidth: 220, flex: "0 0 220px", background: "#f9fafb", borderRadius: 10,
  padding: 12, border: "1px solid #e5e7eb",
};
const dealCard: React.CSSProperties = {
  background: "#fff", borderRadius: 8, padding: 10, marginBottom: 8,
  border: "1px solid #e5e7eb", boxShadow: "0 1px 2px rgba(0,0,0,0.04)",
};
const moveBtn: React.CSSProperties = {
  fontSize: 10, padding: "2px 6px", borderRadius: 4, border: "1px solid #d1d5db",
  background: "#f3f4f6", cursor: "pointer", color: "#374151",
};
