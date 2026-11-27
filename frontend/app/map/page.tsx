"use client";

import dynamic from "next/dynamic";
import { useState, useRef } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { Upload, Layers } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { ChatWidget } from "@/components/ChatWidget";
import { Card, CardHeader, CardTitle } from "@/components/ui/Primitives";
import { Button } from "@/components/ui/Button";
import { api } from "@/lib/api";
import type { Hotspot } from "@/lib/types";

const MapView = dynamic(() => import("@/components/MapView").then((m) => m.MapView), {
  ssr: false,
  loading: () => <div className="flex h-full items-center justify-center text-slate-500">Loading map…</div>,
});

export default function MapPage() {
  const queryClient = useQueryClient();
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [showHeatmap, setShowHeatmap] = useState(true);
  const [importing, setImporting] = useState(false);

  const { data: hotspots } = useQuery<Hotspot[]>({
    queryKey: ["hotspots"],
    queryFn: async () => (await api.get("/api/gps/hotspots")).data,
  });

  async function handleCsvImport(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;
    setImporting(true);
    try {
      const form = new FormData();
      form.append("file", file);
      await api.post("/api/gps/hotspots/import-csv", form, { headers: { "Content-Type": "multipart/form-data" } });
      queryClient.invalidateQueries({ queryKey: ["hotspots"] });
    } finally {
      setImporting(false);
      if (fileInputRef.current) fileInputRef.current.value = "";
    }
  }

  return (
    <AppShell>
      <div className="mb-8 flex items-center justify-between">
        <div>
          <h1 className="font-display text-2xl font-bold text-white">Pollution Map</h1>
          <p className="mt-1 text-sm text-slate-400">GPS-tagged debris hotspots across all surveyed missions</p>
        </div>
        <div className="flex items-center gap-3">
          <Button variant="secondary" onClick={() => setShowHeatmap((v) => !v)}>
            <Layers className="h-4 w-4" /> {showHeatmap ? "Hide" : "Show"} Heatmap
          </Button>
          <input ref={fileInputRef} type="file" accept=".csv" className="hidden" onChange={handleCsvImport} />
          <Button onClick={() => fileInputRef.current?.click()} disabled={importing}>
            <Upload className="h-4 w-4" /> {importing ? "Importing…" : "Import GPS CSV"}
          </Button>
        </div>
      </div>

      <Card className="h-[560px] p-2">
        <MapView hotspots={hotspots ?? []} showHeatmap={showHeatmap} />
      </Card>

      <div className="mt-4 text-xs text-slate-500">
        CSV format: <code className="rounded bg-white/5 px-1.5 py-0.5">mission_name, latitude, longitude, depth_meters, debris_count, severity_weight</code>
      </div>

      <ChatWidget />
    </AppShell>
  );
}
