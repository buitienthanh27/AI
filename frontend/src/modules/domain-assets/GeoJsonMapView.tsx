"use client";

import { MapTrifold } from "@phosphor-icons/react";

import type { GeoJsonFeatureCollection } from "../types";

interface GeoJsonMapViewProps {
  geojson?: GeoJsonFeatureCollection;
}

function flattenCoordinates(geojson: GeoJsonFeatureCollection): Array<[number, number]> {
  return geojson.features.flatMap((feature) => {
    const coordinates = feature.geometry?.coordinates;
    if (!coordinates || feature.geometry?.type !== "Polygon") return [];
    return (coordinates as number[][][])[0].map(([longitude, latitude]) => [longitude, latitude] as [number, number]);
  });
}

function buildPolygonPath(points: Array<[number, number]>, bounds: { minX: number; maxX: number; minY: number; maxY: number }) {
  const width = 320;
  const height = 180;
  const padding = 18;
  const scaleX = (width - padding * 2) / Math.max(bounds.maxX - bounds.minX, 0.0001);
  const scaleY = (height - padding * 2) / Math.max(bounds.maxY - bounds.minY, 0.0001);

  return points
    .map(([longitude, latitude], index) => {
      const x = padding + (longitude - bounds.minX) * scaleX;
      const y = height - padding - (latitude - bounds.minY) * scaleY;
      return `${index === 0 ? "M" : "L"} ${x.toFixed(2)} ${y.toFixed(2)}`;
    })
    .join(" ")
    .concat(" Z");
}

export function GeoJsonMapView({ geojson }: GeoJsonMapViewProps) {
  if (!geojson?.features?.length) {
    return null;
  }

  const allCoordinates = flattenCoordinates(geojson);
  const bounds = {
    minX: Math.min(...allCoordinates.map(([longitude]) => longitude)),
    maxX: Math.max(...allCoordinates.map(([longitude]) => longitude)),
    minY: Math.min(...allCoordinates.map(([, latitude]) => latitude)),
    maxY: Math.max(...allCoordinates.map(([, latitude]) => latitude)),
  };
  const missingDocuments = geojson.features.filter((feature) => feature.properties?.documentStatus !== "available").length;
  const totalArea = geojson.features.reduce((sum, feature) => sum + Number(feature.properties?.areaHa ?? 0), 0);

  return (
    <section className="rounded-2xl p-4 app-surface-soft">
      <div className="mb-4 flex items-center justify-between border-b app-border pb-3">
        <div className="flex items-center gap-2">
          <MapTrifold size={18} className="app-accent" />
          <h3 className="text-xs font-bold uppercase tracking-widest app-muted">Bản đồ vùng trồng</h3>
        </div>
        <span className="rounded-full border app-border bg-[var(--app-input)] px-2.5 py-1 font-mono text-xs app-muted">
          {geojson.features.length} plots
        </span>
      </div>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-[1.5fr_1fr]">
        <div className="overflow-hidden rounded-xl border app-border bg-[var(--app-input)]">
          <svg viewBox="0 0 320 180" role="img" aria-label="Farm plot polygons" className="h-full min-h-[190px] w-full">
            <rect width="320" height="180" fill="var(--app-input)" />
            <path
              d="M18 148 C74 104 112 128 168 74 S244 40 302 28"
              fill="none"
              stroke="color-mix(in srgb, var(--app-muted) 26%, transparent)"
              strokeWidth="1"
            />
            {geojson.features.map((feature, index) => {
              const ring = ((feature.geometry?.coordinates as number[][][] | undefined)?.[0] ?? []).map(
                ([longitude, latitude]) => [longitude, latitude] as [number, number],
              );
              const missing = feature.properties?.documentStatus !== "available";
              return (
                <path
                  key={String(feature.properties?.plotId ?? index)}
                  d={buildPolygonPath(ring, bounds)}
                  fill={missing ? "rgba(245, 158, 11, 0.16)" : "color-mix(in srgb, var(--accent-color) 16%, transparent)"}
                  stroke={missing ? "#f59e0b" : "var(--accent-color)"}
                  strokeWidth="1.5"
                />
              );
            })}
          </svg>
        </div>

        <div className="grid grid-cols-3 gap-2 lg:grid-cols-1">
          <Metric value={totalArea.toFixed(1)} label="ha demo" />
          <Metric value={missingDocuments} label="thiếu hồ sơ" />
          <Metric value={Math.max(0, geojson.features.length - missingDocuments)} label="đã xác minh" />
        </div>
      </div>
    </section>
  );
}

function Metric({ value, label }: { value: string | number; label: string }) {
  return (
    <div className="rounded-xl border app-border bg-[var(--app-input)] p-3.5">
      <p className="font-mono text-lg app-text">{value}</p>
      <p className="mt-1 text-xs app-muted">{label}</p>
    </div>
  );
}
