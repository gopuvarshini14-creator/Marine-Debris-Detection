"use client";

import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { motion } from "framer-motion";
import {
  Video as VideoIcon, ScanEye, Percent, Gauge, Clock, ArrowUpRight,
} from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { ChatWidget } from "@/components/ChatWidget";
import { Card, CardHeader, CardTitle, Badge } from "@/components/ui/Primitives";
import { ClassPieChart, TrendLineChart } from "@/components/charts/Charts";
import { api } from "@/lib/api";
import type { AnalyticsSummary, TrendPoint, Video } from "@/lib/types";
import { severityColor, formatDate } from "@/lib/utils";

export default function DashboardPage() {
  const { data: summary } = useQuery<AnalyticsSummary>({
    queryKey: ["analytics-summary"],
    queryFn: async () => (await api.get("/api/analytics/summary")).data,
  });
  const { data: trend } = useQuery<TrendPoint[]>({
    queryKey: ["analytics-trend"],
    queryFn: async () => (await api.get("/api/analytics/trend")).data,
  });
  const { data: videos } = useQuery<Video[]>({
    queryKey: ["videos", "recent"],
    queryFn: async () => (await api.get("/api/videos?limit=6")).data,
  });

  const cards = [
    { label: "Total Videos", value: summary?.total_videos ?? 0, icon: VideoIcon },
    { label: "Objects Detected", value: summary?.total_objects_detected ?? 0, icon: ScanEye },
    { label: "Avg Confidence", value: summary ? `${(summary.average_confidence * 100).toFixed(1)}%` : "—", icon: Percent },
    { label: "Avg Severity", value: summary?.average_severity_score?.toFixed(1) ?? "—", icon: Gauge },
    { label: "Avg Processing Time", value: summary ? `${summary.average_processing_time_seconds.toFixed(1)}s` : "—", icon: Clock },
  ];

  return (
    <AppShell>
      <div className="mb-8 flex items-center justify-between">
        <div>
          <h1 className="font-display text-2xl font-bold text-white">Dashboard</h1>
          <p className="mt-1 text-sm text-slate-400">Fleet-wide pollution monitoring overview</p>
        </div>
        <Link
          href="/upload"
          className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-current-500 to-bioluminescent-500 px-4 py-2.5 text-sm font-semibold text-abyss-950 shadow-glow"
        >
          New Survey <ArrowUpRight className="h-4 w-4" />
        </Link>
      </div>

      <div className="mb-6 grid grid-cols-2 gap-4 md:grid-cols-3 lg:grid-cols-5">
        {cards.map((c, i) => (
          <motion.div
            key={c.label}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.05 }}
          >
            <Card className="p-5">
              <c.icon className="mb-3 h-5 w-5 text-current-400" />
              <p className="font-display text-2xl font-bold text-white">{c.value}</p>
              <p className="mt-0.5 text-xs text-slate-500">{c.label}</p>
            </Card>
          </motion.div>
        ))}
      </div>

      <div className="mb-6 grid grid-cols-1 gap-6 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle>Monthly Trend</CardTitle>
          </CardHeader>
          <TrendLineChart data={trend ?? []} />
        </Card>
        <Card>
          <CardHeader>
            <CardTitle>Debris Composition</CardTitle>
          </CardHeader>
          <ClassPieChart data={summary?.class_distribution ?? {}} />
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Recent Missions</CardTitle>
          <Link href="/history" className="text-xs font-medium text-current-400 hover:underline">
            View all
          </Link>
        </CardHeader>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-white/5 text-xs uppercase tracking-wide text-slate-500">
                <th className="pb-3 pr-4 font-medium">Mission</th>
                <th className="pb-3 pr-4 font-medium">Status</th>
                <th className="pb-3 pr-4 font-medium">Objects</th>
                <th className="pb-3 pr-4 font-medium">Severity</th>
                <th className="pb-3 font-medium">Date</th>
              </tr>
            </thead>
            <tbody>
              {(videos ?? []).map((v) => (
                <tr key={v.id} className="border-b border-white/5 last:border-0">
                  <td className="py-3 pr-4">
                    <Link href={`/detection?video=${v.id}`} className="font-medium text-slate-100 hover:text-current-400">
                      {v.mission_name}
                    </Link>
                  </td>
                  <td className="py-3 pr-4">
                    <Badge variant={v.status === "completed" ? "success" : v.status === "failed" ? "danger" : "default"}>
                      {v.status}
                    </Badge>
                  </td>
                  <td className="py-3 pr-4 text-slate-300">{v.unique_objects_tracked}</td>
                  <td className="py-3 pr-4">
                    <span className="font-medium" style={{ color: severityColor(v.severity_level) }}>
                      {v.severity_level}
                    </span>
                  </td>
                  <td className="py-3 text-slate-400">{formatDate(v.created_at)}</td>
                </tr>
              ))}
              {(!videos || videos.length === 0) && (
                <tr>
                  <td colSpan={5} className="py-8 text-center text-slate-500">
                    No missions yet. <Link href="/upload" className="text-current-400 hover:underline">Upload your first video</Link>.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </Card>

      <ChatWidget />
    </AppShell>
  );
}
