"use client";

import { MotionButton, type MotionButtonProps } from "@/components/motion/MotionButton";

type GhostButtonProps = MotionButtonProps;

export function GhostButton({ className = "", children, disabled, ...rest }: GhostButtonProps) {
  return (
    <MotionButton
      disabled={disabled}
      className={`inline-flex min-h-10 items-center justify-center gap-2 rounded-full px-4 py-2 text-sm font-medium text-on-surface-variant transition-colors duration-200 hover:bg-surface-container-high hover:text-on-surface disabled:pointer-events-none disabled:opacity-50 focus-ring-accent ${className}`.trim()}
      {...rest}
    >
      {children}
    </MotionButton>
  );
}
