"use client";

import type { ReactNode } from "react";
import { motion, useReducedMotion } from "framer-motion";
import { AlbumMetaRow } from "@/components/AlbumMetaRow";

export type AlbumHeroDensity = "full" | "compact" | "done";

type AlbumHeroProps = {
  density: AlbumHeroDensity;
  title: string;
  artist: string;
  artworkUrl?: string | null;
  artworkAlt: string;
  eyebrow?: string;
  accentHex?: string;
  trackCount: number;
  durationLabel: string;
  yearLabel?: string;
  children?: ReactNode;
};

export function AlbumHero({
  density,
  title,
  artist,
  artworkUrl,
  artworkAlt,
  eyebrow,
  accentHex = "#53e076",
  trackCount,
  durationLabel,
  yearLabel,
  children,
}: AlbumHeroProps) {
  const reducedMotion = useReducedMotion();

  const isFull = density === "full";
  const isDone = density === "done";

  const artworkSize = isFull
    ? "w-full max-w-[280px] sm:max-w-[320px] aspect-square"
    : isDone
      ? "h-28 w-28 sm:h-32 sm:w-32 shrink-0"
      : "h-24 w-24 sm:h-28 sm:w-28 shrink-0";

  const titleClass = isFull
    ? "text-3xl sm:text-4xl lg:text-5xl"
    : isDone
      ? "text-2xl sm:text-3xl"
      : "text-xl sm:text-2xl";

  return (
    <motion.section
      className={`relative overflow-hidden rounded-2xl bg-surface-container p-5 shadow-card sm:p-6 ${isFull ? "lg:p-10" : ""}`.trim()}
      initial={reducedMotion ? { opacity: 0 } : { opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: reducedMotion ? 0.16 : 0.32, ease: [0.22, 1, 0.36, 1] }}
    >
      <div
        className="pointer-events-none absolute -right-20 -top-24 h-72 w-72 rounded-full blur-3xl"
        style={{
          background: `radial-gradient(circle at center, ${accentHex}40 0%, transparent 70%)`,
        }}
      />
      <div className={`relative flex flex-col gap-6 ${isFull ? "sm:flex-row sm:items-end" : "sm:flex-row sm:items-center"}`}>
        <div
          className={`mx-auto overflow-hidden rounded-2xl bg-surface-container-low shadow-album-glow sm:mx-0 ${artworkSize}`}
          style={{ boxShadow: `0 20px 60px -24px ${accentHex}70` }}
        >
          {artworkUrl ? (
            <img src={artworkUrl} alt={artworkAlt} className="h-full w-full object-cover" />
          ) : (
            <div className="flex h-full w-full items-center justify-center bg-surface-container-high text-xs uppercase tracking-[0.2em] text-on-surface-variant">
              No Cover
            </div>
          )}
        </div>

        <div className="min-w-0 flex-1 space-y-4 text-center sm:text-left">
          {eyebrow ? (
            <p className="text-xs font-semibold uppercase tracking-[0.14em] text-on-surface-variant">{eyebrow}</p>
          ) : null}
          <h2 className={`font-headline font-bold tracking-[-0.02em] text-on-surface ${titleClass}`.trim()}>{title}</h2>
          <p className={`${isFull ? "text-lg" : "text-base"} text-on-surface-variant`}>{artist}</p>
          <AlbumMetaRow
            trackCount={trackCount}
            durationLabel={durationLabel}
            yearLabel={yearLabel}
            className={isFull ? "justify-center sm:justify-start" : ""}
          />

          {children ? (
            <div className={`flex flex-wrap items-center gap-3 pt-1 ${isFull ? "justify-center sm:justify-start" : ""}`}>
              {children}
            </div>
          ) : null}
        </div>
      </div>
    </motion.section>
  );
}
