"use client";

import { motion, useReducedMotion } from "framer-motion";
import type { ReactNode } from "react";

type MotionBadgeProps = {
  className?: string;
  children: ReactNode;
};

export function MotionBadge({ className = "", children }: MotionBadgeProps) {
  const reducedMotion = useReducedMotion();

  return (
    <motion.span
      className={className}
      initial={{ opacity: 0, scale: reducedMotion ? 1 : 0.94 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={
        reducedMotion
          ? { duration: 0.14, ease: "easeOut" }
          : { type: "spring", stiffness: 460, damping: 32 }
      }
    >
      {children}
    </motion.span>
  );
}
