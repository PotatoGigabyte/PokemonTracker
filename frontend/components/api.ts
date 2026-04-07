import { CardItem, Dashboard } from "./types";

const API = process.env.NEXT_PUBLIC_API_BASE || "http://localhost:8000";

export async function fetchCards(): Promise<CardItem[]> {
  const r = await fetch(`${API}/cards`, { cache: "no-store" });
  if (!r.ok) throw new Error("Failed to load cards");
  return r.json();
}

export async function fetchDashboard(): Promise<Dashboard> {
  const r = await fetch(`${API}/dashboard`, { cache: "no-store" });
  if (!r.ok) throw new Error("Failed to load dashboard");
  return r.json();
}

export async function createCard(payload: {
  product_name: string;
  status: "In Stock" | "Sold" | "Opened";
  purchase_price: number;
  selling_price: number;
  notes_sourcing?: string;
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
