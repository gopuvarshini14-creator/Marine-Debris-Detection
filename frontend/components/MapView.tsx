"use client";

import { useEffect, useRef } from "react";
import { MapContainer, TileLayer, Marker, Popup, useMap } from "react-leaflet";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import type { Hotspot } from "@/lib/types";
import { severityColor } from "@/lib/utils";

// Fix default marker icon paths (Next.js bundling breaks Leaflet's default asset resolution)
const debrisIcon = (weight: number) =>
  L.divIcon({
    className: "",
    html: `<div style="
      width:16px;height:16px;border-radius:50%;
      background:${severityColor(weight > 0.75 ? "Critical" : weight > 0.5 ? "High" : weight > 0.25 ? "Medium" : "Low")};
      box-shadow:0 0 0 4px rgba(34,211,238,0.15), 0 0 12px rgba(0,0,0,0.4);
      border:2px solid rgba(255,255,255,0.8);
    "></div>`,
    iconSize: [16, 16],
    iconAnchor: [8, 8],
  });

function HeatLayer({ points }: { points: [number, number, number][] }) {
  const map = useMap();
  const layerRef = useRef<any>(null);

  useEffect(() => {
    let mounted = true;
    // leaflet.heat attaches itself to the global L object
    import("leaflet.heat").then(() => {
      if (!mounted) return;
      if (layerRef.current) {
        map.removeLayer(layerRef.current);
      }
      // @ts-ignore - leaflet.heat extends L with heatLayer at runtime
      const heat = L.heatLayer(points, { radius: 30, blur: 25, maxZoom: 12 });
      heat.addTo(map);
      layerRef.current = heat;
    });
    return () => {
      mounted = false;
      if (layerRef.current) map.removeLayer(layerRef.current);
    };
  }, [map, points]);

  return null;
}

export function MapView({ hotspots, showHeatmap = true }: { hotspots: Hotspot[]; showHeatmap?: boolean }) {
  const first = hotspots[0];
  const center: [number, number] = first ? [first.latitude, first.longitude] : [20, 0];

  const heatPoints: [number, number, number][] = hotspots.map((h) => [
    h.latitude,
    h.longitude,
    Math.max(0.2, h.severity_weight),
  ]);

  return (
    <div className="relative h-full w-full">
      <MapContainer center={center} zoom={hotspots.length ? 6 : 2} style={{ height: "100%", width: "100%" }}>
        <TileLayer
          url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
          attribution='&copy; OpenStreetMap &copy; CARTO'
        />
        {showHeatmap && heatPoints.length > 0 && <HeatLayer points={heatPoints} />}
        {hotspots.map((h) => (
          <Marker key={h.id} position={[h.latitude, h.longitude]} icon={debrisIcon(h.severity_weight)}>
            <Popup>
              <div className="text-xs">
                <p className="font-semibold">{h.mission_name}</p>
                <p>Debris count: {h.debris_count}</p>
                <p>Depth: {h.depth_meters ?? "N/A"} m</p>
                <p>Severity weight: {(h.severity_weight * 100).toFixed(0)}%</p>
              </div>
            </Popup>
          </Marker>
        ))}
      </MapContainer>
      {hotspots.length === 0 && (
        <div className="pointer-events-none absolute inset-0 z-[500] flex items-center justify-center">
          <div className="glass-panel-strong rounded-2xl px-6 py-4 text-center">
            <p className="text-sm font-medium text-slate-200">No GPS-tagged missions yet</p>
            <p className="mt-1 max-w-xs text-xs text-slate-400">
              Enter latitude/longitude when uploading a video or image, or import a GPS CSV, to see hotspots here.
            </p>
          </div>
        </div>
      )}
    </div>
  );
}
