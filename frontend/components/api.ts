import { CardItem, Dashboard, PricePoint } from "./types";

const API = process.env.NEXT_PUBLIC_API_BASE || "http://localhost:8000";

async function parse<T>(res: Response): Promise<T> {
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || `Request failed (${res.status})`);
  }
  return res.json();
}

export async function fetchCards(params?: { q?: string; status?: string }): Promise<CardItem[]> {
  const search = new URLSearchParams();
  if (params?.q) search.set("q", params.q);
  if (params?.status) search.set("status", params.status);
  const r = await fetch(`${API}/cards?${search.toString()}`, { cache: "no-store" });
  return parse<CardItem[]>(r);
}

export async function fetchDashboard(): Promise<Dashboard> {
  return parse<Dashboard>(await fetch(`${API}/dashboard`, { cache: "no-store" }));
}

export async function fetchCardHistory(id: number, days = 120): Promise<PricePoint[]> {
  return parse<PricePoint[]>(await fetch(`${API}/cards/${id}/history?days=${days}`, { cache: "no-store" }));
}

export async function createCard(payload: {
  product_name: string;
  status: "In Stock" | "Sold" | "Opened";
  purchase_price: number;
  selling_price: number;
  notes_sourcing?: string;
  source_name?: string;
  purchase_date?: string;
}): Promise<void> {
  const r = await fetch(`${API}/cards`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!r.ok) throw new Error(await r.text());
}

export async function refreshPrice(id: number): Promise<void> {
  const r = await fetch(`${API}/cards/${id}/refresh-price`, { method: "POST" });
  if (!r.ok) throw new Error(await r.text());
}

export async function refreshAllPrices(): Promise<{ refreshed: number; failed: number }> {
  const r = await fetch(`${API}/prices/refresh-all`, { method: "POST" });
  return parse<{ refreshed: number; failed: number }>(r);
}

export async function exportCsv(): Promise<Blob> {
  const r = await fetch(`${API}/export/csv`);
  if (!r.ok) throw new Error(await r.text());
  return r.blob();
}

export async function importCsv(file: File): Promise<{ imported: number; skipped: number }> {
  const form = new FormData();
  form.append("file", file);
  const r = await fetch(`${API}/import/csv`, {
    method: "POST",
    body: form,
  });
  return parse<{ imported: number; skipped: number }>(r);
}
