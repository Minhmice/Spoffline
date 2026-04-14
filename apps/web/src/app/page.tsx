"use client";

import { Sparkles, Wand2 } from "lucide-react";
import { useRouter } from "next/navigation";
import { AlbumHero } from "@/components/AlbumHero";
import { CardSection } from "@/components/CardSection";
import { EmptyState } from "@/components/EmptyState";
import { GhostButton } from "@/components/GhostButton";
import { LinkInputBar } from "@/components/LinkInputBar";
import { PageHeader } from "@/components/PageHeader";
import { PrimaryButton } from "@/components/PrimaryButton";
import { SecondaryButton } from "@/components/SecondaryButton";
import { StatusBadge } from "@/components/StatusBadge";
import { MotionList, MotionListItem } from "@/components/motion/MotionList";
import { MotionPage } from "@/components/motion/MotionPage";
import { useDownloadStore } from "@/lib/download-store";

export default function AnalyzePage() {
  const router = useRouter();
  const {
    url,
    setUrl,
    loading,
    message,
    hasMounted,
    history,
    heroMeta,
    fetchSongs,
    suggestedLoading,
    suggestedArtistName,
    suggestedAlbums,
    suggestedFour,
    suggestShowAll,
    setSuggestShowAll,
    suggestAlbumOnly,
    setSuggestAlbumOnly,
    suggestCollapsed,
    setSuggestCollapsed,
    reshuffleSuggestions,
  } = useDownloadStore();

  const visibleSuggestions = suggestShowAll ? suggestedAlbums : suggestedFour;

  return (
    <MotionPage className="space-y-8">
      <section className="mx-auto flex max-w-3xl flex-col items-center gap-6 text-center">
        <PageHeader
          className="mb-0 w-full"
          title="Album-first downloads"
          subtitle="Paste a Spotify album, playlist, or track. We’ll build your queue with the same backend flow, then move you into download mode."
        />

        <div className="w-full rounded-3xl bg-surface-container p-4 shadow-card sm:p-5">
          <LinkInputBar
            value={url}
            onChange={setUrl}
            busy={loading}
            submitLabel="Analyze"
            onSubmit={async () => {
              const ok = await fetchSongs();
              if (ok) router.push("/download");
            }}
          />
        </div>

        {message ? (
          <div className="w-full rounded-2xl bg-surface-container p-3 text-left text-sm text-on-surface-variant">
            <StatusBadge
              tone={
                message.type === "error"
                  ? "error"
                  : message.type === "success"
                    ? "done"
                    : "idle"
              }
            />
            <p className="mt-2">{message.text}</p>
          </div>
        ) : null}
      </section>

      {heroMeta ? (
        <AlbumHero
          density="full"
          title={heroMeta.title}
          artist={heroMeta.leadArtist}
          artworkUrl={heroMeta.cover}
          artworkAlt={heroMeta.title}
          eyebrow={heroMeta.isPlaylist ? "Playlist ready" : "Album ready"}
          trackCount={heroMeta.trackCount}
          durationLabel={heroMeta.totalDurationLabel}
          yearLabel={heroMeta.yearLabel}
        >
          <PrimaryButton
            type="button"
            onClick={() => router.push("/download")}
            className="w-full sm:w-auto"
          >
            Continue to download
          </PrimaryButton>
          <SecondaryButton
            type="button"
            onClick={() => router.push("/history")}
            className="w-full sm:w-auto"
          >
            Open history
          </SecondaryButton>
        </AlbumHero>
      ) : null}

      <div className="grid gap-5 lg:grid-cols-2">
        <CardSection
          title="Recent sessions"
          description="Quickly reopen a previous album queue."
          action={<StatusBadge tone="idle" label={`${history.length} saved`} />}
        >
          {!hasMounted ? (
            <p className="text-sm text-on-surface-variant">Loading history…</p>
          ) : history.length === 0 ? (
            <EmptyState
              title="No history yet"
              description="Your completed sessions will appear here for one-click reuse."
              icon={<Sparkles className="h-6 w-6" aria-hidden />}
            />
          ) : (
            <MotionList className="space-y-2">
              {history.slice(0, 5).map((entry, idx) => (
                <MotionListItem key={entry.url + entry.downloadedAt + idx}>
                  <div className="flex flex-col gap-2 rounded-xl bg-surface-container-low px-3 py-3 sm:flex-row sm:items-center sm:justify-between">
                    <div className="min-w-0">
                      <p className="truncate text-sm font-semibold text-on-surface">{entry.albumName}</p>
                      <p className="truncate text-xs text-on-surface-variant">{entry.artistName}</p>
                    </div>
                    <GhostButton
                      type="button"
                      className="w-full sm:w-auto"
                      onClick={async () => {
                        const ok = await fetchSongs(entry.url);
                        if (ok) router.push("/download");
                      }}
                    >
                      Reopen queue
                    </GhostButton>
                  </div>
                </MotionListItem>
              ))}
            </MotionList>
          )}
        </CardSection>

        <CardSection
          title="Artist suggestions"
          description={
            suggestedArtistName
              ? `Inspired by ${suggestedArtistName}.`
              : "Suggestions unlock after your first analyzed or downloaded album."
          }
          action={
            <div className="flex items-center gap-2">
              <GhostButton type="button" onClick={() => setSuggestAlbumOnly(true)} className={suggestAlbumOnly ? "text-on-surface" : ""}>
                Albums
              </GhostButton>
              <GhostButton type="button" onClick={() => setSuggestAlbumOnly(false)} className={!suggestAlbumOnly ? "text-on-surface" : ""}>
                All
              </GhostButton>
            </div>
          }
        >
          {suggestedLoading ? (
            <p className="text-sm text-on-surface-variant">Loading suggestions…</p>
          ) : suggestCollapsed ? (
            <EmptyState
              title="Suggestions hidden"
              description="Bring recommendations back when you want another quick pick."
              action={
                <SecondaryButton type="button" onClick={() => setSuggestCollapsed(false)}>
                  Show suggestions
                </SecondaryButton>
              }
            />
          ) : visibleSuggestions.length === 0 ? (
            <EmptyState
              title="No suggestions yet"
              description="Analyze one album first to unlock related recommendations."
              icon={<Wand2 className="h-6 w-6" aria-hidden />}
            />
          ) : (
            <>
              <div className="mb-3 flex flex-wrap gap-2">
                <GhostButton type="button" onClick={reshuffleSuggestions}>
                  Shuffle
                </GhostButton>
                {suggestedAlbums.length > 4 ? (
                  <GhostButton type="button" onClick={() => setSuggestShowAll(!suggestShowAll)}>
                    {suggestShowAll ? "Show less" : "Show all"}
                  </GhostButton>
                ) : null}
                <GhostButton type="button" onClick={() => setSuggestCollapsed(true)}>
                  Hide panel
                </GhostButton>
              </div>

              <MotionList className="grid grid-cols-2 gap-3 sm:grid-cols-3">
                {visibleSuggestions.map((album) => (
                  <MotionListItem key={album.url}>
                    <button
                      type="button"
                      onClick={async () => {
                        const ok = await fetchSongs(album.url);
                        if (ok) {
                          setSuggestCollapsed(true);
                          router.push("/download");
                        }
                      }}
                      className="w-full cursor-pointer rounded-xl bg-surface-container-low p-2 text-left transition-colors duration-200 hover:bg-surface-container-high"
                    >
                      <div className="aspect-square overflow-hidden rounded-lg bg-surface-container-high">
                        {album.image ? (
                          <img
                            src={album.image}
                            alt={album.name}
                            className="h-full w-full object-cover"
                            referrerPolicy="no-referrer"
                          />
                        ) : (
                          <div className="flex h-full items-center justify-center text-xs text-on-surface-variant">No art</div>
                        )}
                      </div>
                      <p className="mt-2 truncate text-sm font-medium text-on-surface">{album.name}</p>
                    </button>
                  </MotionListItem>
                ))}
              </MotionList>
            </>
          )}
        </CardSection>
      </div>
    </MotionPage>
  );
}
