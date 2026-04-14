"use client";

import { useMemo, useState } from "react";
import { History, Sparkles } from "lucide-react";
import { useRouter } from "next/navigation";
import { CardSection } from "@/components/CardSection";
import { EmptyState } from "@/components/EmptyState";
import { GhostButton } from "@/components/GhostButton";
import { PageHeader } from "@/components/PageHeader";
import { PrimaryButton } from "@/components/PrimaryButton";
import { StatusBadge } from "@/components/StatusBadge";
import { MotionList, MotionListItem } from "@/components/motion/MotionList";
import { MotionPage } from "@/components/motion/MotionPage";
import { useDownloadStore } from "@/lib/download-store";

type FilterKey = "all" | "completed" | "failed" | "recent";

export default function HistoryPage() {
  const router = useRouter();
  const { history, hasMounted, fetchSongs } = useDownloadStore();
  const [filter, setFilter] = useState<FilterKey>("all");

  const filteredHistory = useMemo(() => {
    const now = Date.now();

    if (filter === "recent") {
      return history.filter((entry) => now - new Date(entry.downloadedAt).getTime() < 1000 * 60 * 60 * 24 * 7);
    }

    if (filter === "failed") {
      return [];
    }

    return history;
  }, [filter, history]);

  const filterPills: Array<{ key: FilterKey; label: string; count: number }> = [
    { key: "all", label: "All", count: history.length },
    { key: "completed", label: "Completed", count: history.length },
    { key: "failed", label: "Failed", count: 0 },
    {
      key: "recent",
      label: "Recent",
      count: history.filter((entry) => Date.now() - new Date(entry.downloadedAt).getTime() < 1000 * 60 * 60 * 24 * 7).length,
    },
  ];

  return (
    <MotionPage className="space-y-6">
      <PageHeader
        title="History"
        subtitle="Calm archive of completed sessions with fast re-entry into download flow."
      />

      <CardSection
        title="Filters"
        description="Client-side view controls for your previous sessions."
      >
        <div className="flex flex-wrap gap-2">
          {filterPills.map((pill) => (
            <GhostButton
              key={pill.key}
              type="button"
              onClick={() => setFilter(pill.key)}
              className={filter === pill.key ? "bg-surface-container-high text-on-surface" : ""}
            >
              {pill.label} ({pill.count})
            </GhostButton>
          ))}
        </div>
      </CardSection>

      {!hasMounted ? (
        <CardSection>
          <p className="text-sm text-on-surface-variant">Loading history…</p>
        </CardSection>
      ) : filteredHistory.length === 0 ? (
        <EmptyState
          title={filter === "failed" ? "No failed sessions" : "No items in this view"}
          description={
            filter === "failed"
              ? "Your history currently has no failed downloads tracked in this client view."
              : "Start a new analyze session and your completed items will appear here."
          }
          icon={filter === "failed" ? <Sparkles className="h-6 w-6" aria-hidden /> : <History className="h-6 w-6" aria-hidden />}
          action={
            <PrimaryButton type="button" onClick={() => router.push("/")}>
              Analyze another link
            </PrimaryButton>
          }
        />
      ) : (
        <CardSection title="Saved sessions" description="Open queue to download again or jump to Spotify.">
          <MotionList className="space-y-3">
            {filteredHistory.map((entry, idx) => {
              const isRecent = Date.now() - new Date(entry.downloadedAt).getTime() < 1000 * 60 * 60 * 24 * 2;
              return (
                <MotionListItem key={entry.url + entry.downloadedAt + idx}>
                  <div className="grid gap-3 rounded-xl bg-surface-container-low px-4 py-4 sm:grid-cols-[1fr_auto] sm:items-center">
                    <div className="min-w-0">
                      <div className="mb-1 flex flex-wrap items-center gap-2">
                        <p className="truncate text-sm font-semibold text-on-surface">{entry.albumName}</p>
                        <StatusBadge tone="done" label="Completed" />
                        {isRecent ? <StatusBadge tone="loading" label="Recent" /> : null}
                      </div>
                      <p className="truncate text-xs text-on-surface-variant">{entry.artistName}</p>
                      <p className="text-xs text-on-surface-variant">{new Date(entry.downloadedAt).toLocaleString()}</p>
                    </div>

                    <div className="flex flex-col gap-2 sm:flex-row sm:items-center">
                      <PrimaryButton
                        type="button"
                        className="w-full sm:w-auto"
                        onClick={async () => {
                          const ok = await fetchSongs(entry.url);
                          if (ok) router.push("/download");
                        }}
                      >
                        Download again
                      </PrimaryButton>
                      <a
                        href={entry.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="inline-flex min-h-11 w-full items-center justify-center gap-2 rounded-full bg-surface-container-high px-5 py-2.5 text-sm font-medium text-on-surface shadow-card transition-colors duration-200 hover:bg-surface-bright focus-ring-accent sm:w-auto"
                      >
                        Open Spotify
                      </a>
                    </div>
                  </div>
                </MotionListItem>
              );
            })}
          </MotionList>
        </CardSection>
      )}
    </MotionPage>
  );
}
