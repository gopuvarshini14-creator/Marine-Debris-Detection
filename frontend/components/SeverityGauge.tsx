"use client";

import { PieChart, Pie, Cell } from "recharts";
import { severityColor } from "@/lib/utils";

export function SeverityGauge({ score, level, size = 180 }: { score: number; level: string; size?: number }) {
  const color = severityColor(level);
  const data = [
    { name: "value", value: score },
    { name: "rest", value: 100 - score },
  ];

  return (
    <div className="relative flex flex-col items-center justify-center" style={{ width: size, height: size * 0.7 }}>
      <PieChart width={size} height={size}>
        <Pie
          data={data}
          startAngle={180}
          endAngle={0}
          innerRadius={size * 0.32}
          outerRadius={size * 0.42}
          dataKey="value"
          stroke="none"
        >
          <Cell fill={color} />
          <Cell fill="rgba(255,255,255,0.08)" />
        </Pie>
      </PieChart>
      <div className="absolute top-[42%] flex -translate-y-1/2 flex-col items-center">
        <span className="font-display text-3xl font-bold" style={{ color }}>
          {score.toFixed(0)}
        </span>
        <span className="text-xs font-medium uppercase tracking-wider text-slate-400">{level}</span>
      </div>
    </div>
  );
}
