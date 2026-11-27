"use client";

import { useQuery, useQueryClient } from "@tanstack/react-query";
import { Users, VideoIcon, CheckCircle2, Loader2, XCircle, ScanEye } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { ChatWidget } from "@/components/ChatWidget";
import { Card, CardHeader, CardTitle, Badge } from "@/components/ui/Primitives";
import { api } from "@/lib/api";
import type { User } from "@/lib/types";
import { formatDate } from "@/lib/utils";

interface SystemStats {
  total_users: number;
  total_videos: number;
  completed_videos: number;
  processing_videos: number;
  failed_videos: number;
  total_objects_detected: number;
}

export default function AdminPage() {
  const queryClient = useQueryClient();

  const { data: stats } = useQuery<SystemStats>({
    queryKey: ["admin-stats"],
    queryFn: async () => (await api.get("/api/admin/stats")).data,
  });
  const { data: users } = useQuery<User[]>({
    queryKey: ["admin-users"],
    queryFn: async () => (await api.get("/api/admin/users")).data,
  });

  async function toggleActive(id: number) {
    await api.patch(`/api/admin/users/${id}/toggle-active`);
    queryClient.invalidateQueries({ queryKey: ["admin-users"] });
  }

  const statCards = [
    { label: "Total Users", value: stats?.total_users ?? 0, icon: Users },
    { label: "Total Videos", value: stats?.total_videos ?? 0, icon: VideoIcon },
    { label: "Completed", value: stats?.completed_videos ?? 0, icon: CheckCircle2 },
    { label: "Processing", value: stats?.processing_videos ?? 0, icon: Loader2 },
    { label: "Failed", value: stats?.failed_videos ?? 0, icon: XCircle },
    { label: "Objects Detected", value: stats?.total_objects_detected ?? 0, icon: ScanEye },
  ];

  return (
    <AppShell>
      <div className="mb-8">
        <h1 className="font-display text-2xl font-bold text-white">Admin Panel</h1>
        <p className="mt-1 text-sm text-slate-400">System-wide statistics and user management</p>
      </div>

      <div className="mb-6 grid grid-cols-2 gap-4 md:grid-cols-3 lg:grid-cols-6">
        {statCards.map((c) => (
          <Card key={c.label} className="p-5">
            <c.icon className="mb-3 h-5 w-5 text-current-400" />
            <p className="font-display text-2xl font-bold text-white">{c.value}</p>
            <p className="mt-0.5 text-xs text-slate-500">{c.label}</p>
          </Card>
        ))}
      </div>

      <Card>
        <CardHeader><CardTitle>User Management</CardTitle></CardHeader>
        <table className="w-full text-left text-sm">
          <thead>
            <tr className="border-b border-white/5 text-xs uppercase tracking-wide text-slate-500">
              <th className="pb-3 pr-4 font-medium">Name</th>
              <th className="pb-3 pr-4 font-medium">Email</th>
              <th className="pb-3 pr-4 font-medium">Role</th>
              <th className="pb-3 pr-4 font-medium">Status</th>
              <th className="pb-3 pr-4 font-medium">Joined</th>
              <th className="pb-3 font-medium text-right">Actions</th>
            </tr>
          </thead>
          <tbody>
            {(users ?? []).map((u) => (
              <tr key={u.id} className="border-b border-white/5 last:border-0">
                <td className="py-3 pr-4 font-medium text-slate-100">{u.full_name}</td>
                <td className="py-3 pr-4 text-slate-400">{u.email}</td>
                <td className="py-3 pr-4"><Badge className="capitalize">{u.role}</Badge></td>
                <td className="py-3 pr-4">
                  <Badge variant={u.is_active ? "success" : "danger"}>{u.is_active ? "Active" : "Disabled"}</Badge>
                </td>
                <td className="py-3 pr-4 text-slate-400">{formatDate(u.created_at)}</td>
                <td className="py-3 text-right">
                  <button
                    onClick={() => toggleActive(u.id)}
                    className="rounded-lg px-3 py-1 text-xs font-medium text-current-400 hover:bg-white/5"
                  >
                    {u.is_active ? "Disable" : "Enable"}
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </Card>

      <ChatWidget />
    </AppShell>
  );
}
