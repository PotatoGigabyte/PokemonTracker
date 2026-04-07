"use client";
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import { PricePoint } from "./types";

export default function PriceHistoryChart({ points }: { points: PricePoint[] }) {
  const data = points.map((p) => ({
    date: new Date(p.captured_at).toISOString().slice(0, 10),
    price: p.price,
  }));

  if (!data.length) {
    return <div className="small">No history yet. Refresh a price to start tracking trend.</div>;
  }

  return (
    <div className="card" style={{ height: 280 }}>
      <h3>Selected Item Price History</h3>
      <ResponsiveContainer width="100%" height="88%">
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" stroke="#1f2a4e" />
          <XAxis dataKey="date" />
          <YAxis />
          <Tooltip />
          <Line dataKey="price" stroke="#38bdf8" strokeWidth={2} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
