"use client";

import { Link2 } from "lucide-react";
import { PrimaryButton } from "@/components/PrimaryButton";

type LinkInputBarProps = {
  value: string;
  onChange: (value: string) => void;
  onSubmit: () => void;
  busy?: boolean;
  placeholder?: string;
  inputId?: string;
  submitLabel?: string;
};

export function LinkInputBar({
  value,
  onChange,
  onSubmit,
  busy = false,
  placeholder = "Paste a Spotify album or playlist link…",
  inputId = "spotify-link",
  submitLabel = "Analyze link",
}: LinkInputBarProps) {
  return (
    <div className="flex flex-col gap-3 sm:flex-row sm:items-stretch" role="group" aria-busy={busy || undefined}>
      <label className="sr-only" htmlFor={inputId}>
        Spotify album, playlist, or track link
      </label>
      <div className="relative flex min-h-14 flex-1 items-center rounded-2xl bg-surface-container px-4 shadow-card transition-colors duration-200 focus-within:bg-surface-container-high focus-within:ring-2 focus-within:ring-primary/25">
        <Link2 className="mr-3 h-5 w-5 shrink-0 text-on-surface-variant" aria-hidden />
        <input
          id={inputId}
          type="url"
          inputMode="url"
          autoComplete="off"
          placeholder={placeholder}
          className="min-w-0 flex-1 border-none bg-transparent p-0 py-3 text-base text-on-surface outline-none placeholder:text-on-surface-variant focus:border-none focus:outline-none focus:ring-0 focus-visible:outline-none focus-visible:ring-0 focus-visible:ring-offset-0"
          value={value}
          onChange={(event) => onChange(event.target.value)}
          onKeyDown={(event) => {
            if (event.key === "Enter" && !busy) {
              event.preventDefault();
              onSubmit();
            }
          }}
        />
      </div>
      <PrimaryButton type="button" className="shrink-0 sm:self-stretch sm:px-8" onClick={onSubmit} disabled={busy}>
        {busy ? "Analyzing…" : submitLabel}
      </PrimaryButton>
    </div>
  );
}
