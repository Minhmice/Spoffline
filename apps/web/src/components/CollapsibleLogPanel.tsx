"use client";

import { AnimatePresence, motion, useReducedMotion } from "framer-motion";
import { ChevronDown } from "lucide-react";
import { useId, useState } from "react";
import { GhostButton } from "@/components/GhostButton";

type CollapsibleLogPanelProps = {
  lines: string[];
  title?: string;
  emptyMessage?: string;
  defaultOpen?: boolean;
  className?: string;
};

export function CollapsibleLogPanel({
  lines,
  title = "System log",
  emptyMessage = "No logs yet.",
  defaultOpen = false,
  className = "",
}: CollapsibleLogPanelProps) {
  const [open, setOpen] = useState(defaultOpen);
  const reducedMotion = useReducedMotion();
  const panelId = useId();

  return (
    <section className={`overflow-hidden rounded-2xl bg-surface-container-low ${className}`.trim()}>
      <GhostButton
        type="button"
        className="flex w-full items-center justify-between rounded-none px-4 py-3 text-left hover:bg-surface-container-high"
        onClick={() => setOpen((prev) => !prev)}
        aria-expanded={open}
        aria-controls={open ? panelId : undefined}
      >
        <span className="text-sm font-medium text-on-surface">{title}</span>
        <motion.span animate={{ rotate: open ? 180 : 0 }} transition={{ duration: reducedMotion ? 0 : 0.2 }}>
          <ChevronDown className="h-5 w-5 text-on-surface-variant" aria-hidden />
        </motion.span>
      </GhostButton>

      <AnimatePresence initial={false}>
        {open ? (
          <motion.div
            id={panelId}
            initial={reducedMotion ? { opacity: 0 } : { height: 0, opacity: 0.6 }}
            animate={reducedMotion ? { opacity: 1 } : { height: "auto", opacity: 1 }}
            exit={reducedMotion ? { opacity: 0 } : { height: 0, opacity: 0 }}
            transition={{ duration: reducedMotion ? 0.1 : 0.28, ease: [0.22, 1, 0.36, 1] }}
            className="bg-surface-container-lowest"
          >
            <div className="max-h-60 overflow-auto px-4 py-3 font-mono text-xs leading-relaxed text-log-text">
              {lines.length ? lines.map((line, index) => <p key={`${line}-${index}`}>{line}</p>) : <p>{emptyMessage}</p>}
            </div>
          </motion.div>
        ) : null}
      </AnimatePresence>
    </section>
  );
}
