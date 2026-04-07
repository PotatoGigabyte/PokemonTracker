"use client";

import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from "recharts";
import { Dashboard } from "./types";

const COLORS = ["#4e79ff", "#22c55e", "#f97316"];

export default function DashboardCharts({ data }: { data: Dashboard }) {
  return (
    <div className="grid grid-2">
      <div className="card" style={{ height: 320 }}>
        <h3>Biggest Movers (Projected Profit)</h3>
        <ResponsiveContainer width="100%" height="90%">
          <BarChart data={data.biggest_movers.slice(0, 8)}>
            <XAxis dataKey="product_name" hide />
            <YAxis />
            <Tooltip />
            <Bar dataKey="projected_profit" fill="#4e79ff" />
          </BarChart>
        </ResponsiveContainer>
      </div>

      <div className="card" style={{ height: 320 }}>
        <h3>Status Mix</h3>
        <ResponsiveContainer width="100%" height="90%">
          <PieChart>
            <Pie data={data.status_breakdown} dataKey="count" nameKey="status" outerRadius={90} label>
              {data.status_breakdown.map((_, i) => (
                <Cell key={i} fill={COLORS[i % COLORS.length]} />
              ))}
            </Pie>
            <Tooltip />
          </PieChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
