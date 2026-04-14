"use client";

type LogEntry = {
  id: number;
  time: string;
  type: "info" | "success" | "error" | "warn";
  text: string;
};

export function SystemLog({ logs, onClear }: { logs: LogEntry[]; onClear: () => void }) {
  return (
    <details className="group border-t border-white/5 pt-2">
      <summary className="flex cursor-pointer list-none items-center gap-3 py-4 text-white/40 transition hover:text-white/70 [&::-webkit-details-marker]:hidden">
        <span className="material-symbols-outlined text-sm transition group-open:rotate-180" aria-hidden>
          expand_more
        </span>
        <span className="font-headline text-[10px] font-bold uppercase tracking-[0.2em]">System log</span>
      </summary>
      <div className="rounded-xl border border-white/5 bg-surface-container-lowest/80 p-4 font-mono text-[10px] text-white/45">
        <div className="max-h-72 space-y-1 overflow-y-auto">
          {logs.length === 0 ? (
            <span className="text-white/35">Logs appear when you analyze a link or start downloads.</span>
          ) : (
            logs.map((entry) => (
              <div
                key={entry.id}
                className={`flex gap-2 break-words whitespace-pre-wrap ${
                  entry.type === "error"
                    ? "text-red-300/90"
                    : entry.type === "success"
                      ? "text-green-300/90"
                      : entry.type === "warn"
                        ? "text-amber-200/90"
                        : "text-white/45"
                }`}
              >
                <span className="shrink-0 tabular-nums text-white/25">{entry.time}</span>
                <span className="flex-1">{entry.text}</span>
              </div>
            ))
          )}
        </div>
        {logs.length > 0 && (
          <button
            type="button"
            onClick={onClear}
            className="mt-3 text-[10px] font-bold uppercase tracking-wider text-white/35 hover:text-white/60"
          >
            Clear log
          </button>
        )}
      </div>
    </details>
  );
}
