"use client";

import { useState, useEffect, Suspense } from "react";
import { useSearchParams } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import { FileDown, Download, Loader2, Gauge as GaugeIcon } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { ChatWidget } from "@/components/ChatWidget";
import { SeverityGauge } from "@/components/SeverityGauge";
import { Card, CardHeader, CardTitle, Badge } from "@/components/ui/Primitives";
import { Button } from "@/components/ui/Button";
import { api, fetchAuthedBlobUrl, downloadAuthedFile } from "@/lib/api";
import type { VideoDetail } from "@/lib/types";
import { classColor } from "@/lib/utils";

function DetectionContent() {
  const params = useSearchParams();
  const videoId = params.get("video");
  const [progress, setProgress] = useState<{ status: string; processed: number; total: number } | null>(null);
  const [generatingReport, setGeneratingReport] = useState(false);
  const [originalUrl, setOriginalUrl] = useState<string | null>(null);
  const [processedUrl, setProcessedUrl] = useState<string | null>(null);
  const [mediaLoading, setMediaLoading] = useState(false);

  const { data: video } = useQuery<VideoDetail>({
    queryKey: ["video", videoId],
    queryFn: async () => (await api.get(`/api/videos/${videoId}`)).data,
    enabled: !!videoId,
    refetchInterval: (query) => (query.state.data?.status === "processing" || query.state.data?.status === "uploaded" ? 2000 : false),
  });

  useEffect(() => {
    if (!videoId || video?.status !== "processing") return;
    const interval = setInterval(async () => {
      const res = await api.get(`/api/detect/${videoId}/progress`);
      setProgress(res.data);
    }, 1500);
    return () => clearInterval(interval);
  }, [videoId, video?.status]);

  // Media (video/image) endpoints require auth, so <video src=...> / <img src=...>
  // pointed straight at the API URL won't work - fetch them as blobs instead.
  useEffect(() => {
    if (!video || video.status !== "completed" || !videoId) return;
    let cancelled = false;
    setMediaLoading(true);
    Promise.all([
      fetchAuthedBlobUrl(`/api/videos/${videoId}/download/original`),
      fetchAuthedBlobUrl(`/api/videos/${videoId}/download/processed`),
    ])
      .then(([orig, proc]) => {
        if (cancelled) return;
        setOriginalUrl(orig);
        setProcessedUrl(proc);
      })
      .finally(() => !cancelled && setMediaLoading(false));
    return () => {
      cancelled = true;
      if (originalUrl) URL.revokeObjectURL(originalUrl);
      if (processedUrl) URL.revokeObjectURL(processedUrl);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [video?.status, videoId]);

  async function handleGenerateReport() {
    if (!videoId || !video) return;
    setGeneratingReport(true);
    try {
      await api.post(`/api/reports/${videoId}/generate`);
      await downloadAuthedFile(`/api/reports/${videoId}/download`, `MarineGuard_Report_${video.mission_name}.pdf`);
    } catch {
      alert("Report generation failed.");
    } finally {
      setGeneratingReport(false);
    }
  }

  async function handleDownloadProcessed() {
    if (!videoId || !video) return;
    const ext = video.media_type === "image" ? "jpg" : "mp4";
    await downloadAuthedFile(`/api/videos/${videoId}/download/processed`, `processed_${video.mission_name}.${ext}`);
  }

  if (!videoId) {
    return <EmptyDetectionState />;
  }

  if (!video) {
    return (
      <div className="flex h-64 items-center justify-center">
        <Loader2 className="h-6 w-6 animate-spin text-current-400" />
      </div>
    );
  }

  const pct = progress && progress.total > 0 ? Math.round((progress.processed / progress.total) * 100) : 0;
  const isImage = video.media_type === "image";

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-display text-2xl font-bold text-white">{video.mission_name}</h1>
          <div className="mt-1 flex items-center gap-2">
            <Badge variant={video.status === "completed" ? "success" : video.status === "failed" ? "danger" : "default"}>
              {video.status}
            </Badge>
            <Badge>{isImage ? "Image" : "Video"}</Badge>
            <span className="text-xs text-slate-500">{video.original_filename}</span>
          </div>
        </div>
        {video.status === "completed" && (
          <Button onClick={handleGenerateReport} disabled={generatingReport}>
            <FileDown className="h-4 w-4" /> {generatingReport ? "Generating…" : "Generate PDF Report"}
          </Button>
        )}
      </div>

      {(video.status === "processing" || video.status === "uploaded") && (
        <Card>
          <div className="flex items-center gap-4">
            <Loader2 className="h-5 w-5 animate-spin text-current-400" />
            <div className="flex-1">
              <div className="mb-2 flex justify-between text-sm">
                <span className="text-slate-300">{isImage ? "Analyzing image…" : "Processing frames…"}</span>
                <span className="text-current-400">{progress ? `${progress.processed} / ${progress.total}` : "starting…"}</span>
              </div>
              {!isImage && (
                <div className="h-2 w-full overflow-hidden rounded-full bg-white/10">
                  <div className="h-full rounded-full bg-gradient-to-r from-current-500 to-bioluminescent-500 transition-all" style={{ width: `${pct}%` }} />
                </div>
              )}
            </div>
          </div>
        </Card>
      )}

      {video.status === "failed" && (
        <Card className="border-red-500/30 bg-red-500/5">
          <p className="text-sm text-red-400">Processing failed. Try re-uploading, or check the confidence/IoU settings.</p>
        </Card>
      )}

      {video.status === "completed" && (
        <>
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
            <Card className="lg:col-span-2 space-y-4">
              <CardHeader>
                <CardTitle>Original vs. Processed</CardTitle>
              </CardHeader>
              {mediaLoading ? (
                <div className="flex h-48 items-center justify-center text-slate-500">
                  <Loader2 className="h-5 w-5 animate-spin" />
                </div>
              ) : (
                <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                  <div>
                    <p className="mb-2 text-xs font-medium text-slate-500">ORIGINAL</p>
                    {isImage ? (
                      <img src={originalUrl ?? undefined} className="w-full rounded-xl bg-black" alt="original" />
                    ) : (
                      <video controls className="w-full rounded-xl bg-black" src={originalUrl ?? undefined} />
                    )}
                  </div>
                  <div>
                    <p className="mb-2 text-xs font-medium text-slate-500">PROCESSED (ANNOTATED)</p>
                    {isImage ? (
                      <img src={processedUrl ?? undefined} className="w-full rounded-xl bg-black" alt="processed" />
                    ) : (
                      <video controls className="w-full rounded-xl bg-black" src={processedUrl ?? undefined} />
                    )}
                  </div>
                </div>
              )}
              <button
                onClick={handleDownloadProcessed}
                className="inline-flex items-center gap-2 text-sm text-current-400 hover:underline"
              >
                <Download className="h-4 w-4" /> Download processed {isImage ? "image" : "video"}
              </button>
            </Card>

            <Card className="flex flex-col items-center justify-center">
              <CardHeader className="w-full">
                <CardTitle className="flex items-center gap-2">
                  <GaugeIcon className="h-4 w-4 text-current-400" /> Pollution Severity
                </CardTitle>
              </CardHeader>
              <SeverityGauge score={video.severity_score} level={video.severity_level} size={200} />
              <div className="mt-4 grid w-full grid-cols-2 gap-3 text-center text-sm">
                <Stat label="Objects" value={video.unique_objects_tracked} />
                <Stat label={isImage ? "Detections" : "Frames"} value={isImage ? video.total_objects_detected : video.frames_processed} />
                {!isImage && <Stat label="Avg FPS" value={video.avg_fps.toFixed(1)} />}
                <Stat label="Confidence" value={`${(video.avg_confidence * 100).toFixed(0)}%`} />
              </div>
            </Card>
          </div>

          <Card>
            <CardHeader>
              <CardTitle>Detected Objects ({video.detections.length})</CardTitle>
            </CardHeader>
            <div className="max-h-96 overflow-y-auto">
              <table className="w-full text-left text-sm">
                <thead className="sticky top-0 bg-abyss-900/95">
                  <tr className="border-b border-white/5 text-xs uppercase tracking-wide text-slate-500">
                    <th className="py-2 pr-4 font-medium">{isImage ? "#" : "Track ID"}</th>
                    <th className="py-2 pr-4 font-medium">Class</th>
                    {!isImage && <th className="py-2 pr-4 font-medium">Frames Seen</th>}
                    <th className="py-2 pr-4 font-medium">Best Confidence</th>
                    <th className="py-2 font-medium">Avg Confidence</th>
                  </tr>
                </thead>
                <tbody>
                  {video.detections.map((d, idx) => (
                    <tr key={d.id} className="border-b border-white/5 last:border-0">
                      <td className="py-2 pr-4 text-slate-400">#{isImage ? idx + 1 : d.track_id}</td>
                      <td className="py-2 pr-4">
                        <span className="inline-flex items-center gap-1.5">
                          <span className="h-2 w-2 rounded-full" style={{ background: classColor(d.class_name) }} />
                          {d.class_name}
                        </span>
                      </td>
                      {!isImage && <td className="py-2 pr-4 text-slate-300">{d.frame_count}</td>}
                      <td className="py-2 pr-4 text-slate-300">{(d.best_confidence * 100).toFixed(1)}%</td>
                      <td className="py-2 text-slate-300">{(d.avg_confidence * 100).toFixed(1)}%</td>
                    </tr>
                  ))}
                  {video.detections.length === 0 && (
                    <tr>
                      <td colSpan={isImage ? 4 : 5} className="py-8 text-center text-slate-500">
                        No debris detected{isImage ? " in this image" : " in this video"}. Try lowering the confidence threshold.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </Card>
        </>
      )}
    </div>
  );
}

function Stat({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="rounded-xl bg-white/5 py-3">
      <p className="font-display text-lg font-bold text-white">{value}</p>
      <p className="text-[11px] text-slate-500">{label}</p>
    </div>
  );
}

function EmptyDetectionState() {
  return (
    <Card className="flex flex-col items-center justify-center py-20 text-center">
      <p className="text-slate-400">No video selected. Upload a video or image, or pick one from your history, to view detection results.</p>
    </Card>
  );
}

export default function DetectionPage() {
  return (
    <AppShell>
      <Suspense fallback={<div className="text-slate-500">Loading…</div>}>
        <DetectionContent />
      </Suspense>
      <ChatWidget />
    </AppShell>
  );
}
