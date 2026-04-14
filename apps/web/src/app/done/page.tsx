"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { CheckCircle2 } from "lucide-react";
import { AlbumHero } from "@/components/AlbumHero";
import { CardSection } from "@/components/CardSection";
import { EmptyState } from "@/components/EmptyState";
import { PageHeader } from "@/components/PageHeader";
import { PrimaryButton } from "@/components/PrimaryButton";
import { SecondaryButton } from "@/components/SecondaryButton";
import { StatusBadge } from "@/components/StatusBadge";
import { MotionPage } from "@/components/motion/MotionPage";
import { useDownloadStore } from "@/lib/download-store";

export default function DonePage() {
  const router = useRouter();
  const { songs, paths, progress, failCount, heroMeta } = useDownloadStore();

  const completed = Object.keys(paths).length;
  const total = songs.length || progress.total;
  const hasCompletion = completed > 0 || progress.current >= progress.total;

  if (!heroMeta || total === 0 || !hasCompletion) {
    return (
      <MotionPage>
        <EmptyState
          title="No completed session yet"
          description="Finish one download flow to unlock this completion summary page."
          action={
            <Link
              href="/"
              className="inline-flex min-h-11 items-center justify-center gap-2 rounded-full bg-gradient-to-br from-primary to-primary-dim px-5 py-2.5 text-sm font-semibold text-on-primary shadow-primary-soft transition-colors duration-200 hover:brightness-[1.04] focus-ring-accent"
            >
              Start analyzing
            </Link>
          }
        />
      </MotionPage>
    );
  }

  return (
    <MotionPage className="space-y-6">
      <PageHeader
        title="Download complete"
        subtitle="Session finished. Review outcomes and choose the next step."
      />

      <CardSection className="bg-primary/10" title="Success" description="Your premium album-first flow has reached completion.">
        <div className="flex items-center gap-3 text-sm text-on-surface">
          <CheckCircle2 className="h-5 w-5 text-success" aria-hidden />
          <span>
            {completed} of {total} files generated
            {failCount > 0 ? ` · ${failCount} failed` : " · no failures"}
          </span>
        </div>
      </CardSection>

      {heroMeta ? (
        <AlbumHero
          density="done"
          title={heroMeta.title}
          artist={heroMeta.leadArtist}
          artworkUrl={heroMeta.cover}
          artworkAlt={heroMeta.title}
          eyebrow="Completed"
          trackCount={heroMeta.trackCount}
          durationLabel={heroMeta.totalDurationLabel}
          yearLabel={heroMeta.yearLabel}
        >
          <StatusBadge tone={failCount > 0 ? "error" : "done"} label={failCount > 0 ? "Completed with issues" : "Completed"} />
        </AlbumHero>
      ) : null}

      <CardSection title="Completion summary" description="Session totals and readiness for next actions.">
        <div className="grid gap-3 sm:grid-cols-3">
          <div className="rounded-xl bg-surface-container-low p-4">
            <p className="text-xs uppercase tracking-[0.12em] text-on-surface-variant">Files</p>
            <p className="mt-1 text-xl font-semibold text-on-surface">
              {completed}/{total}
            </p>
          </div>
          <div className="rounded-xl bg-surface-container-low p-4">
            <p className="text-xs uppercase tracking-[0.12em] text-on-surface-variant">Failed</p>
            <p className="mt-1 text-xl font-semibold text-on-surface">{failCount}</p>
          </div>
          <div className="rounded-xl bg-surface-container-low p-4">
            <p className="text-xs uppercase tracking-[0.12em] text-on-surface-variant">Status</p>
            <p className="mt-1 text-xl font-semibold text-on-surface">{failCount > 0 ? "Needs review" : "Ready"}</p>
          </div>
        </div>
      </CardSection>

      <CardSection title="Next actions">
        <div className="grid gap-2 sm:grid-cols-3">
          <PrimaryButton type="button" className="w-full" onClick={() => router.push("/")}>
            Analyze another
          </PrimaryButton>
          <SecondaryButton type="button" className="w-full" onClick={() => router.push("/download")}>
            Back to queue
          </SecondaryButton>
          <SecondaryButton type="button" className="w-full" onClick={() => router.push("/history")}>
            Open history
          </SecondaryButton>
        </div>
      </CardSection>
    </MotionPage>
  );
}
