"use client";

import {
  PieChart, Pie, Cell, Tooltip, ResponsiveContainer, Legend,
  BarChart, Bar, XAxis, YAxis, CartesianGrid,
  LineChart, Line,
} from "recharts";
import { classColor } from "@/lib/utils";

const TOOLTIP_STYLE = {
  background: "rgba(7, 26, 46, 0.95)",
  border: "1px solid rgba(255,255,255,0.1)",
  borderRadius: 12,
  color: "#e2e8f0",
  fontSize: 13,
};

// React 18/19 Strict Mode double-invokes effects on mount, which eats
// ResponsiveContainer's first ResizeObserver measurement and can leave the
// chart permanently sized at 0 (a known Recharts issue). `initialDimension`
// gives it a real fallback size to render at immediately, so the chart is
// never blank while waiting on the observer to (re)fire.
const INITIAL_DIM = { width: 520, height: 260 };
const INITIAL_DIM_TALL = { width: 520, height: 280 };

export function ClassPieChart({ data }: { data: Record<string, number> }) {
  const entries = Object.entries(data).map(([name, value]) => ({ name, value }));
  if (entries.length === 0) {
    return <EmptyState label="No detections yet" />;
  }
  return (
    <div style={{ width: "100%", height: 260 }}>
      <ResponsiveContainer width="100%" height="100%" initialDimension={INITIAL_DIM}>
        <PieChart>
          <Pie data={entries} dataKey="value" nameKey="name" innerRadius={55} outerRadius={90} paddingAngle={3}>
            {entries.map((e) => (
              <Cell key={e.name} fill={classColor(e.name)} stroke="rgba(0,0,0,0.2)" />
            ))}
          </Pie>
          <Tooltip contentStyle={TOOLTIP_STYLE} />
          <Legend wrapperStyle={{ fontSize: 12, color: "#94a3b8" }} />
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
}

export function ClassBarChart({ data }: { data: Record<string, number> }) {
  const entries = Object.entries(data).map(([name, count]) => ({ name, count }));
  if (entries.length === 0) return <EmptyState label="No detections yet" />;
  return (
    <div style={{ width: "100%", height: 260 }}>
      <ResponsiveContainer width="100%" height="100%" initialDimension={INITIAL_DIM}>
        <BarChart data={entries}>
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" />
          <XAxis dataKey="name" stroke="#64748b" fontSize={12} />
          <YAxis stroke="#64748b" fontSize={12} />
          <Tooltip contentStyle={TOOLTIP_STYLE} cursor={{ fill: "rgba(255,255,255,0.03)" }} />
          <Bar dataKey="count" radius={[6, 6, 0, 0]}>
            {entries.map((e) => (
              <Cell key={e.name} fill={classColor(e.name)} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

export function TrendLineChart({
  data,
}: {
  data: { month: string; videos: number; objects: number; avg_severity: number }[];
}) {
  if (data.length === 0) return <EmptyState label="Not enough history yet for a trend" />;
  return (
    <div style={{ width: "100%", height: 280 }}>
      <ResponsiveContainer width="100%" height="100%" initialDimension={INITIAL_DIM_TALL}>
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" />
          <XAxis dataKey="month" stroke="#64748b" fontSize={12} />
          <YAxis stroke="#64748b" fontSize={12} />
          <Tooltip contentStyle={TOOLTIP_STYLE} />
          <Legend wrapperStyle={{ fontSize: 12, color: "#94a3b8" }} />
          <Line type="monotone" dataKey="objects" stroke="#22d3ee" strokeWidth={2.5} dot={{ r: 3 }} name="Objects Detected" />
          <Line type="monotone" dataKey="avg_severity" stroke="#f97316" strokeWidth={2.5} dot={{ r: 3 }} name="Avg Severity" />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}

function EmptyState({ label }: { label: string }) {
  return (
    <div className="flex h-[260px] items-center justify-center text-sm text-slate-500">
      {label}
    </div>
  );
}
