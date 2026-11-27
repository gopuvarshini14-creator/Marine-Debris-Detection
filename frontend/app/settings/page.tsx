"use client";

import { useState, useEffect } from "react";
import { AppShell } from "@/components/AppShell";
import { ChatWidget } from "@/components/ChatWidget";
import { Card, CardHeader, CardTitle, Label } from "@/components/ui/Primitives";
import { Button } from "@/components/ui/Button";

interface SettingsState {
  confidence: number;
  iou: number;
  modelName: string;
  preprocessing: boolean;
  tracking: boolean;
  autoReport: boolean;
  language: string;
}

const DEFAULTS: SettingsState = {
  confidence: 0.25,
  iou: 0.45,
  modelName: "yolov8m_marine",
  preprocessing: true,
  tracking: true,
  autoReport: false,
  language: "en",
};

export default function SettingsPage() {
  const [settings, setSettings] = useState<SettingsState>(DEFAULTS);
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    const stored = localStorage.getItem("mg_settings");
    if (stored) setSettings(JSON.parse(stored));
  }, []);

  function save() {
    localStorage.setItem("mg_settings", JSON.stringify(settings));
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  }

  return (
    <AppShell>
      <div className="mb-8">
        <h1 className="font-display text-2xl font-bold text-white">Settings</h1>
        <p className="mt-1 text-sm text-slate-400">Default detection parameters applied to new uploads</p>
      </div>

      <div className="max-w-2xl space-y-6">
        <Card>
          <CardHeader><CardTitle>Detection Defaults</CardTitle></CardHeader>
          <div className="space-y-5">
            <div>
              <div className="mb-1.5 flex justify-between text-xs text-slate-400">
                <span>Confidence Threshold</span>
                <span className="text-current-400">{settings.confidence.toFixed(2)}</span>
              </div>
              <input type="range" min={0.05} max={0.95} step={0.05} value={settings.confidence}
                onChange={(e) => setSettings((s) => ({ ...s, confidence: Number(e.target.value) }))}
                className="w-full accent-current-400" />
            </div>
            <div>
              <div className="mb-1.5 flex justify-between text-xs text-slate-400">
                <span>IoU Threshold</span>
                <span className="text-current-400">{settings.iou.toFixed(2)}</span>
              </div>
              <input type="range" min={0.1} max={0.9} step={0.05} value={settings.iou}
                onChange={(e) => setSettings((s) => ({ ...s, iou: Number(e.target.value) }))}
                className="w-full accent-current-400" />
            </div>
            <div>
              <Label>Model Selection</Label>
              <select
                value={settings.modelName}
                onChange={(e) => setSettings((s) => ({ ...s, modelName: e.target.value }))}
                className="w-full rounded-lg border border-white/10 bg-white/5 px-3.5 py-2.5 text-sm text-slate-100 focus:outline-none focus:ring-2 focus:ring-current-400/20"
              >
                <option value="yolov8m_marine">YOLOv8m Marine Debris (default)</option>
                <option value="yolov11_marine" disabled>YOLOv11 Marine (coming soon)</option>
                <option value="rtdetr_marine" disabled>RT-DETR Marine (coming soon)</option>
              </select>
              <p className="mt-1.5 text-[11px] text-slate-500">
                The backend detector registry is modular — new architectures can be added without frontend changes.
              </p>
            </div>
          </div>
        </Card>

        <Card>
          <CardHeader><CardTitle>Pipeline Options</CardTitle></CardHeader>
          <div className="space-y-4">
            <ToggleRow label="Enable underwater preprocessing" checked={settings.preprocessing}
              onChange={(v) => setSettings((s) => ({ ...s, preprocessing: v }))} />
            <ToggleRow label="Enable ByteTrack object tracking" checked={settings.tracking}
              onChange={(v) => setSettings((s) => ({ ...s, tracking: v }))} />
            <ToggleRow label="Auto-generate PDF report on completion" checked={settings.autoReport}
              onChange={(v) => setSettings((s) => ({ ...s, autoReport: v }))} />
          </div>
        </Card>

        <Card>
          <CardHeader><CardTitle>Interface</CardTitle></CardHeader>
          <div>
            <Label>Language</Label>
            <select
              value={settings.language}
              onChange={(e) => setSettings((s) => ({ ...s, language: e.target.value }))}
              className="w-full rounded-lg border border-white/10 bg-white/5 px-3.5 py-2.5 text-sm text-slate-100 focus:outline-none focus:ring-2 focus:ring-current-400/20"
            >
              <option value="en">English</option>
              <option value="es">Español</option>
              <option value="fr">Français</option>
              <option value="pt">Português</option>
            </select>
          </div>
        </Card>

        <div className="flex items-center gap-3">
          <Button onClick={save}>Save Settings</Button>
          {saved && <span className="text-sm text-bioluminescent-400">Saved ✓</span>}
        </div>
      </div>

      <ChatWidget />
    </AppShell>
  );
}

function ToggleRow({ label, checked, onChange }: { label: string; checked: boolean; onChange: (v: boolean) => void }) {
  return (
    <div className="flex items-center justify-between">
      <span className="text-sm text-slate-300">{label}</span>
      <button
        onClick={() => onChange(!checked)}
        className={`relative h-6 w-11 rounded-full transition-colors ${checked ? "bg-current-500" : "bg-white/10"}`}
      >
        <span className={`absolute top-0.5 h-5 w-5 rounded-full bg-white transition-transform ${checked ? "translate-x-5" : "translate-x-0.5"}`} />
      </button>
    </div>
  );
}
