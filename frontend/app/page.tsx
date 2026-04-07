"use client";

import { useEffect, useMemo, useState } from "react";
import { createCard, fetchCards, fetchDashboard, refreshPrice } from "../components/api";
import DashboardCharts from "../components/DashboardCharts";
import { CardItem, Dashboard, CardStatus } from "../components/types";

const initialForm = {
  product_name: "",
  status: "In Stock" as CardStatus,
  purchase_price: 0,
  selling_price: 0,
  notes_sourcing: "",
};

export default function HomePage() {
  const [cards, setCards] = useState<CardItem[]>([]);
  const [dashboard, setDashboard] = useState<Dashboard | null>(null);
  const [form, setForm] = useState(initialForm);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string>("");

  const reload = async () => {
    setLoading(true);
    setError("");
    try {
      const [c, d] = await Promise.all([fetchCards(), fetchDashboard()]);
      setCards(c);
      setDashboard(d);
    } catch (e: any) {
      setError(e.message || "Failed to load");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { reload(); }, []);

  const onCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await createCard(form);
      setForm(initialForm);
      await reload();
    } catch (e: any) {
      setError(e.message || "Create failed");
    }
  };

  const quickStats = useMemo(() => dashboard?.summary, [dashboard]);

  return (
    <main className="grid" style={{ gap: 20 }}>
      <h1>Pokemon Portfolio Tracker</h1>
      <p className="small">Tracks projected profit, realized cash flow, and biggest value movers.</p>

      {error && <div className="card" style={{ borderColor: "#b91c1c" }}>{error}</div>}

      {quickStats && (
        <div className="grid grid-4">
          <div className="card"><div className="small">Total Capital Invested</div><h2>${quickStats.total_capital_invested.toFixed(2)}</h2></div>
          <div className="card"><div className="small">Net Position</div><h2>${quickStats.net_position.toFixed(2)}</h2></div>
          <div className="card"><div className="small">Projected Portfolio Profit</div><h2>${quickStats.projected_portfolio_profit.toFixed(2)}</h2></div>
          <div className="card"><div className="small">Counts (Stock/Sold/Opened)</div><h2>{quickStats.in_stock_count}/{quickStats.sold_count}/{quickStats.opened_count}</h2></div>
        </div>
      )}

      {dashboard && <DashboardCharts data={dashboard} />}

      <div className="card">
        <h3>Add Product</h3>
        <form className="grid grid-4" onSubmit={onCreate}>
          <div>
            <label>Product Name</label>
            <input value={form.product_name} onChange={(e) => setForm({ ...form, product_name: e.target.value })} required />
          </div>
          <div>
            <label>Status</label>
            <select value={form.status} onChange={(e) => setForm({ ...form, status: e.target.value as CardStatus })}>
              <option>In Stock</option>
              <option>Sold</option>
              <option>Opened</option>
            </select>
          </div>
          <div>
            <label>Purchase Price</label>
            <input type="number" step="0.01" value={form.purchase_price} onChange={(e) => setForm({ ...form, purchase_price: Number(e.target.value) })} required />
          </div>
          <div>
            <label>Selling Price</label>
            <input type="number" step="0.01" value={form.selling_price} onChange={(e) => setForm({ ...form, selling_price: Number(e.target.value) })} required />
          </div>
          <div style={{ gridColumn: "1 / span 3" }}>
            <label>Notes / Sourcing</label>
            <input value={form.notes_sourcing} onChange={(e) => setForm({ ...form, notes_sourcing: e.target.value })} />
          </div>
          <div style={{ display: "flex", alignItems: "end" }}>
            <button type="submit">Add</button>
          </div>
        </form>
      </div>

      <div className="card">
        <h3>Inventory</h3>
        {loading ? <p>Loading...</p> : (
          <table>
            <thead>
              <tr>
                <th>Product</th>
                <th>Status</th>
                <th>Buy</th>
                <th>Sell / Market</th>
                <th>Projected Profit</th>
                <th>Total Current Money</th>
                <th>Source Notes</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {cards.map((c) => (
                <tr key={c.id}>
                  <td>{c.product_name}</td>
                  <td>{c.status}</td>
                  <td>${c.purchase_price.toFixed(2)}</td>
                  <td>${c.selling_price.toFixed(2)}</td>
                  <td>${c.projected_profit.toFixed(2)}</td>
                  <td>${c.total_current_money.toFixed(2)}</td>
                  <td>{c.notes_sourcing || "-"}</td>
                  <td>
                    <button onClick={async () => { try { await refreshPrice(c.id); await reload(); } catch (e:any){ setError(e.message || 'Refresh failed'); } }}>
                      Refresh Price
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </main>
  );
}
