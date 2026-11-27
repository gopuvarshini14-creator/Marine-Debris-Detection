"use client";

import { useState } from "react";
import Link from "next/link";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { Trash2, Eye } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { ChatWidget } from "@/components/ChatWidget";
import { Card, Badge } from "@/components/ui/Primitives";
import { api } from "@/lib/api";
import type { Video, VideoStatus } from "@/lib/types";
import { formatDate, severityColor } from "@/lib/utils";

const STATUS_FILTERS: (VideoStatus | "all")[] = ["all", "completed", "processing", "uploaded", "failed"];

export default function HistoryPage() {
  const queryClient = useQueryClient();
  const [filter, setFilter] = useState<VideoStatus | "all">("all");

  const { data: videos } = useQuery<Video[]>({
    queryKey: ["videos", "all"],
    queryFn: async () => (await api.get("/api/videos?limit=200")).data,
  });

  async function handleDelete(id: number) {
    if (!confirm("Delete this mission and all associated data? This cannot be undone.")) return;
    await api.delete(`/api/videos/${id}`);
    queryClient.invalidateQueries({ queryKey: ["videos"] });
  }

  const filtered = (videos ?? []).filter((v) => filter === "all" || v.status === filter);

  return (
    <AppShell>
      <div className="mb-8">
        <h1 className="font-display text-2xl font-bold text-white">Mission History</h1>
        <p className="mt-1 text-sm text-slate-400">Browse, review, and manage all past survey missions</p>
      </div>

      <div className="mb-5 flex gap-2">
        {STATUS_FILTERS.map((s) => (
          <button
            key={s}
            onClick={() => setFilter(s)}
            className={`rounded-full px-3.5 py-1.5 text-xs font-medium capitalize transition-colors ${
              filter === s ? "bg-current-500 text-abyss-950" : "glass-panel text-slate-400 hover:text-slate-100"
            }`}
          >
            {s}
          </button>
        ))}
      </div>

      <Card>
        <table className="w-full text-left text-sm">
          <thead>
            <tr className="border-b border-white/5 text-xs uppercase tracking-wide text-slate-500">
              <th className="pb-3 pr-4 font-medium">Mission</th>
              <th className="pb-3 pr-4 font-medium">Status</th>
              <th className="pb-3 pr-4 font-medium">Objects</th>
              <th className="pb-3 pr-4 font-medium">Severity</th>
              <th className="pb-3 pr-4 font-medium">Uploaded</th>
              <th className="pb-3 font-medium text-right">Actions</th>
            </tr>
          </thead>
          <tbody>
            {filtered.map((v) => (
              <tr key={v.id} className="border-b border-white/5 last:border-0">
                <td className="py-3 pr-4 font-medium text-slate-100">{v.mission_name}</td>
                <td className="py-3 pr-4">
                  <Badge variant={v.status === "completed" ? "success" : v.status === "failed" ? "danger" : "default"}>
                    {v.status}
                  </Badge>
                </td>
                <td className="py-3 pr-4 text-slate-300">{v.unique_objects_tracked}</td>
                <td className="py-3 pr-4">
                  <span className="font-medium" style={{ color: severityColor(v.severity_level) }}>{v.severity_level}</span>
                </td>
                <td className="py-3 pr-4 text-slate-400">{formatDate(v.created_at)}</td>
                <td className="py-3 text-right">
                  <div className="flex justify-end gap-2">
                    <Link href={`/detection?video=${v.id}`} className="rounded-lg p-1.5 text-slate-400 hover:bg-white/5 hover:text-current-400">
                      <Eye className="h-4 w-4" />
                    </Link>
                    <button onClick={() => handleDelete(v.id)} className="rounded-lg p-1.5 text-slate-400 hover:bg-red-500/10 hover:text-red-400">
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                </td>
              </tr>
            ))}
            {filtered.length === 0 && (
              <tr>
                <td colSpan={6} className="py-10 text-center text-slate-500">No missions match this filter.</td>
              </tr>
            )}
          </tbody>
        </table>
      </Card>

      <ChatWidget />
    </AppShell>
  );
}
