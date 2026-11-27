import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";
import type { SeverityLevel } from "./types";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export const SEVERITY_COLORS: Record<string, string> = {
  Low: "#22c55e",
  Medium: "#eab308",
  High: "#f97316",
  Critical: "#ef4444",
};

export function severityColor(level: string): string {
  return SEVERITY_COLORS[level] || "#64748b";
}

export function formatPercent(v: number, digits = 1): string {
  return `${(v * 100).toFixed(digits)}%`;
}

export function formatDate(iso: string | null): string {
  if (!iso) return "—";
  return new Date(iso).toLocaleString(undefined, {
    year: "numeric",
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export const CLASS_COLORS: Record<string, string> = {
  plastic: "#22d3ee",
  metal: "#f97316",
  glass: "#a78bfa",
  rubber: "#f472b6",
  fabric: "#facc15",
  fishing_net: "#ef4444",
};

export function classColor(name: string): string {
  return CLASS_COLORS[name.toLowerCase()] || "#5eead4";
}
