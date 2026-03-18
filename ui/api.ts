const BASE = "/api/v1/crm";

function authHeaders(): Record<string, string> {
  const token = localStorage.getItem("access_token") ?? "";
  return { "Content-Type": "application/json", Authorization: `Bearer ${token}` };
}

function toQuery(params: Record<string, unknown>): string {
  const clean = Object.entries(params).filter(([, v]) => v !== undefined && v !== null && v !== "");
  return new URLSearchParams(clean as [string, string][]).toString();
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, { ...init, headers: authHeaders() });
  if (!res.ok) throw new Error(await res.text());
  if (res.status === 204) return undefined as T;
  return res.json();
}

// ── Contacts ──────────────────────────────────────────────────────────────────
export const crmApi = {
  contacts: {
    list:   (clientId?: number) => request<any[]>(`/contacts${clientId ? `?client_id=${clientId}` : ""}`),
    get:    (id: number)        => request<any>(`/contacts/${id}`),
    create: (data: any)         => request<any>("/contacts", { method: "POST", body: JSON.stringify(data) }),
    update: (id: number, data: any) => request<any>(`/contacts/${id}`, { method: "PUT", body: JSON.stringify(data) }),
    delete: (id: number)        => request<void>(`/contacts/${id}`, { method: "DELETE" }),
  },

  activities: {
    list:     (params?: { client_id?: number; deal_id?: number; status?: string; overdue?: boolean }) =>
      request<any[]>(`/activities?${toQuery(params ?? {})}`),
    create:   (data: any) => request<any>("/activities", { method: "POST", body: JSON.stringify(data) }),
    update:   (id: number, data: any) => request<any>(`/activities/${id}`, { method: "PUT", body: JSON.stringify(data) }),
    delete:   (id: number) => request<void>(`/activities/${id}`, { method: "DELETE" }),
  },

  pipeline: {
    summary:      ()          => request<any>("/pipeline"),
    stages:       ()          => request<any[]>("/stages"),
    createStage:  (data: any) => request<any>("/stages", { method: "POST", body: JSON.stringify(data) }),
    deals:        (params?: { stage_id?: number; status?: string }) =>
      request<any[]>(`/deals?${toQuery(params ?? {})}`),
    createDeal:   (data: any) => request<any>("/deals", { method: "POST", body: JSON.stringify(data) }),
    updateDeal:   (id: number, data: any) => request<any>(`/deals/${id}`, { method: "PUT", body: JSON.stringify(data) }),
    deleteDeal:   (id: number) => request<void>(`/deals/${id}`, { method: "DELETE" }),
  },

  leads: {
    list:        (stage?: string) => request<any[]>(`/leads${stage ? `?stage=${stage}` : ""}`),
    create:      (data: any) => request<any>("/leads", { method: "POST", body: JSON.stringify(data) }),
    update:      (id: number, data: any) => request<any>(`/leads/${id}`, { method: "PUT", body: JSON.stringify(data) }),
    convert:     (id: number, clientId: number) => request<any>(`/leads/${id}/convert?client_id=${clientId}`, { method: "POST" }),
    delete:      (id: number) => request<void>(`/leads/${id}`, { method: "DELETE" }),
    notes:       (leadId: number) => request<any[]>(`/leads/${leadId}/notes`),
    addNote:     (leadId: number, content: string) =>
      request<any>(`/leads/${leadId}/notes`, { method: "POST", body: JSON.stringify({ content }) }),
    deleteNote:  (leadId: number, noteId: number) =>
      request<void>(`/leads/${leadId}/notes/${noteId}`, { method: "DELETE" }),
  },
};
