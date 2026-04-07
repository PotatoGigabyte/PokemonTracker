"use client";

import { useEffect, useMemo, useState } from "react";
import {
  createCard,
  exportCsv,
  fetchCardHistory,
  fetchCards,
  fetchDashboard,
  importCsv,
  refreshAllPrices,
  refreshPrice,
} from "../components/api";
import DashboardCharts from "../components/DashboardCharts";
import PriceHistoryChart from "../components/PriceHistoryChart";
import { CardItem, CardStatus, Dashboard } from "../components/types";

const initialForm = {
  product_name: "",
  status: "In Stock" as CardStatus,
  purchase_price: 0,
  selling_price: 0,
  notes_sourcing: "",
  source_name: "",
  purchase_date: "",
};

export default function HomePage() {
  const [cards, setCards] = useState<CardItem[]>([]);
  const [dashboard, setDashboard] = useState<Dashboard | null>(null);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [history, setHistory] = useState<any[]>([]);
  const [form, setForm] = useState(initialForm);
  const [query, setQuery] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string>("");
  const [notice, setNotice] = useState<string>("");

  const reload = async () => {
    setLoading(true);
    setError("");
    try {
      const [c, d] = await Promise.all([
        fetchCards({ q: query || undefined, status: statusFilter || undefined }),
        fetchDashboard(),
      ]);
      setCards(c);
      setDashboard(d);
      if (selectedId) {
        const points = await fetchCardHistory(selectedId, 180);
        setHistory(points);
      }
    } catch (e: any) {
      setError(e.message || "Failed to load");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    reload();
  }, [query, statusFilter]);

  const onCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setNotice("");
    try {
      await createCard(form);
      setForm(initialForm);
      setNotice("Product added.");
      await reload();
    } catch (e: any) {
      setError(e.message || "Create failed");
    }
  };

  const onSelect = async (id: number) => {
    setSelectedId(id);
    try {
      const points = await fetchCardHistory(id, 180);
      setHistory(points);
    } catch (e: any) {
      setError(e.message || "History load failed");
    }
  };

  const quickStats = useMemo(() => dashboard?.summary, [dashboard]);

  const onExport = async () => {
    try {
      const blob = await exportCsv();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "pokemon_tracker_export.csv";
      a.click();
      URL.revokeObjectURL(url);
      setNotice("CSV exported.");
    } catch (e: any) {
      setError(e.message || "Export failed");
    }
  };

  const onImport = async (file: File) => {
    try {
      const res = await importCsv(file);
      setNotice(`Imported ${res.imported}, skipped ${res.skipped}.`);
      await reload();
    } catch (e: any) {
      setError(e.message || "Import failed");
    }
  };

  return (
    <main className="grid" style={{ gap: 20 }}>
      <h1>Pokemon Portfolio Tracker</h1>
      <p className="small">Consumer-ready tracker for sealed inventory, realized cash flow, and market momentum.</p>

      {error && <div className="card" style={{ borderColor: "#b91c1c" }}>{error}</div>}
      {notice && <div className="card" style={{ borderColor: "#16a34a" }}>{notice}</div>}

      <div className="toolbar">
        <button onClick={reload} className="secondary">Refresh Dashboard</button>
        <button onClick={async () => {
          try {
            const r = await refreshAllPrices();
            setNotice(`Price refresh done. Updated ${r.refreshed}, failed ${r.failed}.`);
            await reload();
          } catch (e: any) {
            setError(e.message || "Bulk refresh failed");
          }
        }}>Refresh All Prices</button>
        <button onClick={onExport} className="secondary">Export CSV</button>
        <label className="badge" style={{ cursor: "pointer" }}>
          Import CSV
          <input type="file" accept=".csv" style={{ display: "none" }} onChange={(e) => {
            const f = e.target.files?.[0];
            if (f) onImport(f);
          }} />
        </label>
      </div>

      {quickStats && (
        <div className="grid grid-4">
          <div className="card"><div className="small">Total Capital Invested</div><h2>${quickStats.total_capital_invested.toFixed(2)}</h2></div>
          <div className="card"><div className="small">Net Position</div><h2>${quickStats.net_position.toFixed(2)}</h2></div>
          <div className="card"><div className="small">Projected Portfolio Profit</div><h2>${quickStats.projected_portfolio_profit.toFixed(2)}</h2></div>
          <div className="card"><div className="small">Counts (Stock/Sold/Opened)</div><h2>{quickStats.in_stock_count}/{quickStats.sold_count}/{quickStats.opened_count}</h2></div>
        </div>
      )}

      {dashboard && <DashboardCharts data={dashboard} />}
      <PriceHistoryChart points={history as any} />

      <div className="card">
        <h3>Add Product</h3>
        <form className="grid grid-3" onSubmit={onCreate}>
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
            <label>Source (Store)</label>
            <input value={form.source_name} onChange={(e) => setForm({ ...form, source_name: e.target.value })} placeholder="Target / Walmart / Pokemon Center" />
          </div>
          <div>
            <label>Purchase Price</label>
            <input type="number" step="0.01" value={form.purchase_price} onChange={(e) => setForm({ ...form, purchase_price: Number(e.target.value) })} required />
          </div>
          <div>
            <label>Selling / Market Price</label>
            <input type="number" step="0.01" value={form.selling_price} onChange={(e) => setForm({ ...form, selling_price: Number(e.target.value) })} required />
          </div>
          <div>
            <label>Purchase Date</label>
            <input type="date" value={form.purchase_date} onChange={(e) => setForm({ ...form, purchase_date: e.target.value })} />
          </div>
          <div style={{ gridColumn: "1 / span 2" }}>
            <label>Notes / Sourcing Details</label>
            <input value={form.notes_sourcing} onChange={(e) => setForm({ ...form, notes_sourcing: e.target.value })} />
          </div>
          <div style={{ display: "flex", alignItems: "end" }}>
            <button type="submit">Add Product</button>
          </div>
        </form>
      </div>

      <div className="card">
        <h3>Inventory</h3>
        <div className="toolbar" style={{ marginBottom: 12 }}>
          <input placeholder="Search product..." value={query} onChange={(e) => setQuery(e.target.value)} />
          <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
            <option value="">All Statuses</option>
            <option value="In Stock">In Stock</option>
            <option value="Sold">Sold</option>
            <option value="Opened">Opened</option>
          </select>
        </div>

        {loading ? <p>Loading...</p> : (
          <table>
            <thead>
              <tr>
                <th>Product</th>
                <th>Status</th>
                <th>Buy</th>
                <th>Sell/Market</th>
                <th>Projected</th>
                <th>Current Money</th>
                <th>Source</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {cards.map((c) => (
                <tr key={c.id}>
                  <td>
                    <strong>{c.product_name}</strong>
                    <div className="small">{c.notes_sourcing || "-"}</div>
                  </td>
                  <td>{c.status}</td>
                  <td>${c.purchase_price.toFixed(2)}</td>
                  <td>${c.selling_price.toFixed(2)}</td>
                  <td>${c.projected_profit.toFixed(2)}</td>
                  <td>${c.total_current_money.toFixed(2)}</td>
                  <td>{c.source_name || "Unknown"}</td>
                  <td>
                    <div className="row-actions">
                      <button className="secondary" onClick={() => onSelect(c.id)}>View Trend</button>
                      <button onClick={async () => {
                        try {
                          await refreshPrice(c.id);
                          setNotice(`Refreshed ${c.product_name}`);
                          await reload();
                        } catch (e: any) {
                          setError(e.message || "Refresh failed");
                        }
                      }}>Refresh Price</button>
                    </div>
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
