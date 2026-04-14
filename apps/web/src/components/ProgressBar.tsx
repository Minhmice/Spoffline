"use client";

import { motion, useReducedMotion } from "framer-motion";

type ProgressBarProps = {
  value: number;
  label?: string;
  active?: boolean;
  className?: string;
};

export function ProgressBar({ value, label = "Progress", active = false, className = "" }: ProgressBarProps) {
  const reducedMotion = useReducedMotion();
  const percent = Math.min(100, Math.max(0, Math.round(value)));

  return (
    <div className={className}>
      <div className="mb-2 flex items-center justify-between text-xs text-on-surface-variant">
        <span>{label}</span>
        <span className="tabular-nums text-on-surface">{percent}%</span>
      </div>
      <div className="relative h-2 overflow-hidden rounded-full bg-surface-container-high">
        <motion.div
          className="absolute inset-y-0 left-0 rounded-full bg-primary shadow-primary-soft"
          initial={false}
          animate={{ width: `${percent}%` }}
          transition={reducedMotion ? { duration: 0 } : { type: "spring", stiffness: 130, damping: 22 }}
        >
          {active && !reducedMotion ? (
            <div className="progress-shimmer absolute inset-0 rounded-full" aria-hidden />
          ) : null}
        </motion.div>
      </div>
    </div>
  );
}
