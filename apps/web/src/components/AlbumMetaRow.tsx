import { Calendar, Clock3, Disc3 } from "lucide-react";

type AlbumMetaRowProps = {
  trackCount: number;
  durationLabel: string;
  yearLabel?: string;
  className?: string;
};

export function AlbumMetaRow({
  trackCount,
  durationLabel,
  yearLabel,
  className = "",
}: AlbumMetaRowProps) {
  return (
    <div className={`flex flex-wrap items-center gap-x-6 gap-y-2 text-sm text-on-surface-variant ${className}`.trim()}>
      <span className="inline-flex items-center gap-1.5">
        <Disc3 className="h-4 w-4 text-on-surface-variant" aria-hidden />
        {trackCount} tracks
      </span>
      <span className="inline-flex items-center gap-1.5">
        <Clock3 className="h-4 w-4 text-on-surface-variant" aria-hidden />
        {durationLabel}
      </span>
      {yearLabel ? (
        <span className="inline-flex items-center gap-1.5">
          <Calendar className="h-4 w-4 text-on-surface-variant" aria-hidden />
          {yearLabel}
        </span>
      ) : null}
    </div>
  );
}
