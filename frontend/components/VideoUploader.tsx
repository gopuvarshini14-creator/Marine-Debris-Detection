"use client";

import { useState, useCallback, DragEvent } from "react";
import { useRouter } from "next/navigation";
import { UploadCloud, Film, Image as ImageIcon, MapPin, SlidersHorizontal } from "lucide-react";
import { Card, CardHeader, CardTitle, Input, Label } from "./ui/Primitives";
import { Button } from "./ui/Button";
import { api } from "@/lib/api";

const VIDEO_ACCEPT = ".mp4,.avi,.mov,.mkv,video/*";
const IMAGE_ACCEPT = ".jpg,.jpeg,.png,.bmp,.webp,image/*";

export function VideoUploader() {
  const router = useRouter();
  const [mode, setMode] = useState<"video" | "image">("video");
  const [file, setFile] = useState<File | null>(null);
  const [dragging, setDragging] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [missionName, setMissionName] = useState("");
  const [latitude, setLatitude] = useState("");
  const [longitude, setLongitude] = useState("");
  const [depth, setDepth] = useState("");
  const [confidence, setConfidence] = useState(0.25);
  const [iou, setIou] = useState(0.45);
  const [preprocessing, setPreprocessing] = useState(true);
  const [tracking, setTracking] = useState(true);

  function switchMode(next: "video" | "image") {
    setMode(next);
    setFile(null);
    setError(null);
  }

  const onDrop = useCallback((e: DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    setDragging(false);
    const dropped = e.dataTransfer.files?.[0];
    if (dropped) setFile(dropped);
  }, []);

  async function handleUpload() {
    if (!file) return;
    setUploading(true);
    setError(null);
    try {
      const form = new FormData();
      form.append("file", file);
      form.append("mission_name", missionName || "Untitled Mission");
      if (latitude) form.append("latitude", latitude);
      if (longitude) form.append("longitude", longitude);
      if (depth) form.append("depth_meters", depth);
      form.append("confidence_threshold", String(confidence));
      form.append("iou_threshold", String(iou));
      form.append("preprocessing_enabled", String(preprocessing));
      form.append("tracking_enabled", String(tracking));

      const res = await api.post("/api/videos/upload", form, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      const videoId = res.data.id;
      // Images process synchronously (fast) and return the finished result
      // immediately; videos kick off a background task the detection page polls.
      await api.post(`/api/detect/${videoId}/run`);
      router.push(`/detection?video=${videoId}`);
    } catch (err: any) {
      setError(err?.response?.data?.detail || "Upload failed. Please try again.");
    } finally {
      setUploading(false);
    }
  }

  return (
    <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            {mode === "video" ? <Film className="h-4 w-4 text-current-400" /> : <ImageIcon className="h-4 w-4 text-current-400" />}
            {mode === "video" ? "Video Source" : "Image Source"}
          </CardTitle>
          <div className="flex gap-1 rounded-lg bg-white/5 p-1">
            <button
              onClick={() => switchMode("video")}
              className={`rounded-md px-3 py-1.5 text-xs font-medium transition-colors ${
                mode === "video" ? "bg-current-500 text-abyss-950" : "text-slate-400 hover:text-slate-100"
              }`}
            >
              Video
            </button>
            <button
              onClick={() => switchMode("image")}
              className={`rounded-md px-3 py-1.5 text-xs font-medium transition-colors ${
                mode === "image" ? "bg-current-500 text-abyss-950" : "text-slate-400 hover:text-slate-100"
              }`}
            >
              Image
            </button>
          </div>
        </CardHeader>

        <div
          onDragOver={(e) => {
            e.preventDefault();
            setDragging(true);
          }}
          onDragLeave={() => setDragging(false)}
          onDrop={onDrop}
          className={`flex h-64 cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed transition-colors ${
            dragging ? "border-current-400 bg-current-400/5" : "border-white/15 hover:border-white/25"
          }`}
          onClick={() => document.getElementById("mg-file-input")?.click()}
        >
          <input
            id="mg-file-input"
            type="file"
            accept={mode === "video" ? VIDEO_ACCEPT : IMAGE_ACCEPT}
            className="hidden"
            onChange={(e) => setFile(e.target.files?.[0] || null)}
          />
          {mode === "image" && file ? (
            <img src={URL.createObjectURL(file)} alt="preview" className="max-h-56 rounded-lg object-contain" />
          ) : (
            <>
              <UploadCloud className="mb-3 h-10 w-10 text-current-400" />
              {file ? (
                <p className="text-sm font-medium text-slate-100">{file.name}</p>
              ) : mode === "video" ? (
                <>
                  <p className="text-sm font-medium text-slate-200">Drag & drop your ROV / underwater video</p>
                  <p className="mt-1 text-xs text-slate-500">MP4, AVI, or MOV — up to 500MB</p>
                </>
              ) : (
                <>
                  <p className="text-sm font-medium text-slate-200">Drag & drop an underwater photo</p>
                  <p className="mt-1 text-xs text-slate-500">JPG, PNG, or WEBP — single-frame debris detection</p>
                </>
              )}
            </>
          )}
        </div>

        {error && <p className="mt-3 text-sm text-red-400">{error}</p>}

        <Button className="mt-5 w-full" onClick={handleUpload} disabled={!file || uploading}>
          {uploading
            ? mode === "image"
              ? "Analyzing image…"
              : "Uploading & starting analysis…"
            : "Upload & Run Detection"}
        </Button>
      </Card>

      <div className="space-y-6">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <MapPin className="h-4 w-4 text-current-400" /> Mission Metadata
            </CardTitle>
          </CardHeader>
          <div className="space-y-4">
            <div>
              <Label>Mission Name</Label>
              <Input value={missionName} onChange={(e) => setMissionName(e.target.value)} placeholder="Reef Survey Alpha" />
            </div>
            <div className="grid grid-cols-3 gap-3">
              <div>
                <Label>Latitude</Label>
                <Input value={latitude} onChange={(e) => setLatitude(e.target.value)} placeholder="12.9716" />
              </div>
              <div>
                <Label>Longitude</Label>
                <Input value={longitude} onChange={(e) => setLongitude(e.target.value)} placeholder="77.5946" />
              </div>
              <div>
                <Label>Depth (m)</Label>
                <Input value={depth} onChange={(e) => setDepth(e.target.value)} placeholder="18" />
              </div>
            </div>
          </div>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <SlidersHorizontal className="h-4 w-4 text-current-400" /> Detection Settings
            </CardTitle>
          </CardHeader>
          <div className="space-y-4">
            <div>
              <div className="mb-1.5 flex justify-between text-xs text-slate-400">
                <span>Confidence Threshold</span>
                <span className="text-current-400">{confidence.toFixed(2)}</span>
              </div>
              <input
                type="range" min={0.05} max={0.95} step={0.05} value={confidence}
                onChange={(e) => setConfidence(Number(e.target.value))}
                className="w-full accent-current-400"
              />
            </div>
            <div>
              <div className="mb-1.5 flex justify-between text-xs text-slate-400">
                <span>IoU Threshold</span>
                <span className="text-current-400">{iou.toFixed(2)}</span>
              </div>
              <input
                type="range" min={0.1} max={0.9} step={0.05} value={iou}
                onChange={(e) => setIou(Number(e.target.value))}
                className="w-full accent-current-400"
              />
            </div>
            <div className="flex items-center justify-between pt-1">
              <span className="text-sm text-slate-300">Underwater Enhancement (CLAHE, gamma, white balance)</span>
              <ToggleSwitch checked={preprocessing} onChange={setPreprocessing} />
            </div>
            <div className="flex items-center justify-between">
              <span className="text-sm text-slate-300">
                Object Tracking (ByteTrack)
                {mode === "image" && <span className="ml-1.5 text-slate-500">— N/A for single images</span>}
              </span>
              <ToggleSwitch checked={mode === "image" ? false : tracking} onChange={setTracking} disabled={mode === "image"} />
            </div>
          </div>
        </Card>
      </div>
    </div>
  );
}

function ToggleSwitch({
  checked, onChange, disabled = false,
}: { checked: boolean; onChange: (v: boolean) => void; disabled?: boolean }) {
  return (
    <button
      onClick={() => !disabled && onChange(!checked)}
      disabled={disabled}
      className={`relative h-6 w-11 rounded-full transition-colors disabled:opacity-40 ${checked ? "bg-current-500" : "bg-white/10"}`}
    >
      <span
        className={`absolute top-0.5 h-5 w-5 rounded-full bg-white transition-transform ${
          checked ? "translate-x-5" : "translate-x-0.5"
        }`}
      />
    </button>
  );
}
