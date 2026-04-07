"use client";

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  LineChart,
  Line,
  CartesianGrid,
} from "recharts";
import { Dashboard } from "./types";

const COLORS = ["#4e79ff", "#22c55e", "#f97316", "#eab308", "#ef4444"];

export default function DashboardCharts({ data }: { data: Dashboard }) {
  return (
    <div className="grid grid-2">
      <div className="card" style={{ height: 320 }}>
        <h3>Net Position Trend</h3>
        <ResponsiveContainer width="100%" height="90%">
          <LineChart data={data.net_position_series}>
            <CartesianGrid strokeDasharray="3 3" stroke="#1f2a4e" />
            <XAxis dataKey="date" />
            <YAxis />
            <Tooltip />
            <Line type="monotone" dataKey="net_position" stroke="#22c55e" strokeWidth={2} />
          </LineChart>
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
        <h3>Source ROI (%)</h3>
        <ResponsiveContainer width="100%" height="90%">
          <BarChart data={data.source_performance.slice(0, 8)}>
            <XAxis dataKey="source" />
            <YAxis />
            <Tooltip />
            <Bar dataKey="roi_percent" fill="#eab308" />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
