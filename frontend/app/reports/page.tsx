"use client";

import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { FileText, Download, Loader2 } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { ChatWidget } from "@/components/ChatWidget";
import { Card } from "@/components/ui/Primitives";
import { Button } from "@/components/ui/Button";
import { api, downloadAuthedFile } from "@/lib/api";
import type { Video } from "@/lib/types";
import { formatDate, severityColor } from "@/lib/utils";

export default function ReportsPage() {
  const [generatingId, setGeneratingId] = useState<number | null>(null);
  const { data: videos } = useQuery<Video[]>({
    queryKey: ["videos", "completed"],
    queryFn: async () => (await api.get("/api/videos?limit=100")).data,
  });

  const completed = (videos ?? []).filter((v) => v.status === "completed");

  async function handleGenerate(id: number, missionName: string) {
    setGeneratingId(id);
    try {
      await api.post(`/api/reports/${id}/generate`);
      await downloadAuthedFile(`/api/reports/${id}/download`, `MarineGuard_Report_${missionName}.pdf`);
    } catch (err) {
      alert("Report generation failed. Check that the video finished processing successfully.");
    } finally {
      setGeneratingId(null);
    }
  }

  return (
    <AppShell>
      <div className="mb-8">
        <h1 className="font-display text-2xl font-bold text-white">Reports</h1>
        <p className="mt-1 text-sm text-slate-400">Generate mission-ready PDF environmental reports</p>
      </div>

      <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
        {completed.map((v) => (
          <Card key={v.id} className="flex flex-col">
            <div className="mb-4 flex items-start justify-between">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-current-500/15">
                <FileText className="h-5 w-5 text-current-400" />
              </div>
              <span className="text-xs font-medium" style={{ color: severityColor(v.severity_level) }}>
                {v.severity_level}
              </span>
            </div>
            <h3 className="font-display text-base font-semibold text-slate-100">{v.mission_name}</h3>
            <p className="mt-1 text-xs text-slate-500">{formatDate(v.completed_at)}</p>
            <div className="mt-3 flex gap-4 text-xs text-slate-400">
              <span>{v.unique_objects_tracked} objects</span>
              <span>{v.severity_score}/100</span>
            </div>
            <Button size="sm" className="mt-4 w-full" onClick={() => handleGenerate(v.id, v.mission_name)} disabled={generatingId === v.id}>
              {generatingId === v.id ? <Loader2 className="h-4 w-4 animate-spin" /> : <Download className="h-4 w-4" />}
              {generatingId === v.id ? "Generating…" : "Generate & Download"}
            </Button>
          </Card>
        ))}
        {completed.length === 0 && (
          <p className="col-span-full py-16 text-center text-slate-500">No completed missions available for reporting yet.</p>
        )}
      </div>

      <ChatWidget />
    </AppShell>
  );
}
