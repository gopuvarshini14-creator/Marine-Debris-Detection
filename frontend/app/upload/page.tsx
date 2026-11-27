"use client";

import { AppShell } from "@/components/AppShell";
import { VideoUploader } from "@/components/VideoUploader";
import { ChatWidget } from "@/components/ChatWidget";

export default function UploadPage() {
  return (
    <AppShell>
      <div className="mb-8">
        <h1 className="font-display text-2xl font-bold text-white">Upload Video</h1>
        <p className="mt-1 text-sm text-slate-400">
          Upload ROV or diver footage to run debris detection, tracking, and severity assessment.
        </p>
      </div>
      <VideoUploader />
      <ChatWidget />
    </AppShell>
  );
}
