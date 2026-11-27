"use client";

import { useQuery } from "@tanstack/react-query";
import { AppShell } from "@/components/AppShell";
import { ChatWidget } from "@/components/ChatWidget";
import { Card, CardHeader, CardTitle } from "@/components/ui/Primitives";
import { ClassPieChart, ClassBarChart, TrendLineChart } from "@/components/charts/Charts";
import { api } from "@/lib/api";
import type { AnalyticsSummary, TrendPoint } from "@/lib/types";
import { severityColor } from "@/lib/utils";

export default function AnalyticsPage() {
  const { data: summary } = useQuery<AnalyticsSummary>({
    queryKey: ["analytics-summary"],
    queryFn: async () => (await api.get("/api/analytics/summary")).data,
  });
  const { data: trend } = useQuery<TrendPoint[]>({
    queryKey: ["analytics-trend"],
    queryFn: async () => (await api.get("/api/analytics/trend")).data,
  });
  const { data: severityDist } = useQuery<Record<string, number>>({
    queryKey: ["severity-distribution"],
    queryFn: async () => (await api.get("/api/analytics/severity-distribution")).data,
  });

  return (
    <AppShell>
      <div className="mb-8">
        <h1 className="font-display text-2xl font-bold text-white">Analytics</h1>
        <p className="mt-1 text-sm text-slate-400">Detection accuracy, composition, and pollution trends across all missions</p>
      </div>

      <div className="mb-6 grid grid-cols-2 gap-4 md:grid-cols-4">
        <MetricCard label="Total Videos" value={summary?.total_videos ?? 0} />
        <MetricCard label="Frames Processed" value={summary?.frames_processed ?? 0} />
        <MetricCard label="Detection Accuracy (avg conf.)" value={summary ? `${(summary.average_confidence * 100).toFixed(1)}%` : "—"} />
        <MetricCard label="Avg Processing Time" value={summary ? `${summary.average_processing_time_seconds.toFixed(1)}s` : "—"} />
      </div>

      <div className="mb-6 grid grid-cols-1 gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader><CardTitle>Class Distribution</CardTitle></CardHeader>
          <ClassPieChart data={summary?.class_distribution ?? {}} />
        </Card>
        <Card>
          <CardHeader><CardTitle>Detections by Material</CardTitle></CardHeader>
          <ClassBarChart data={summary?.class_distribution ?? {}} />
        </Card>
      </div>

      <div className="mb-6 grid grid-cols-1 gap-6 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <CardHeader><CardTitle>Monthly Trend</CardTitle></CardHeader>
          <TrendLineChart data={trend ?? []} />
        </Card>
        <Card>
          <CardHeader><CardTitle>Severity Distribution</CardTitle></CardHeader>
          <div className="space-y-3 pt-2">
            {["Low", "Medium", "High", "Critical"].map((level) => {
              const count = severityDist?.[level] ?? 0;
              const total = Object.values(severityDist ?? {}).reduce((a, b) => a + b, 0) || 1;
              const pct = (count / total) * 100;
              return (
                <div key={level}>
                  <div className="mb-1 flex justify-between text-xs">
                    <span className="text-slate-300">{level}</span>
                    <span className="text-slate-500">{count}</span>
                  </div>
                  <div className="h-2 w-full overflow-hidden rounded-full bg-white/5">
                    <div className="h-full rounded-full" style={{ width: `${pct}%`, background: severityColor(level) }} />
                  </div>
                </div>
              );
            })}
          </div>
        </Card>
      </div>

      <Card>
        <CardHeader><CardTitle>Material Percentages</CardTitle></CardHeader>
        <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-6">
          {Object.entries(summary?.class_percentages ?? {}).map(([cls, pct]) => (
            <div key={cls} className="rounded-xl bg-white/5 p-4 text-center">
              <p className="font-display text-xl font-bold text-current-400">{pct}%</p>
              <p className="mt-1 text-xs capitalize text-slate-500">{cls}</p>
            </div>
          ))}
          {(!summary || Object.keys(summary.class_percentages).length === 0) && (
            <p className="col-span-full py-6 text-center text-sm text-slate-500">No completed missions yet</p>
          )}
        </div>
      </Card>

      <ChatWidget />
    </AppShell>
  );
}

function MetricCard({ label, value }: { label: string; value: string | number }) {
  return (
    <Card className="p-5">
      <p className="font-display text-2xl font-bold text-white">{value}</p>
      <p className="mt-0.5 text-xs text-slate-500">{label}</p>
    </Card>
  );
}
