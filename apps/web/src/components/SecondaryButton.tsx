"use client";

import { MotionButton, type MotionButtonProps } from "@/components/motion/MotionButton";

type SecondaryButtonProps = MotionButtonProps;

export function SecondaryButton({ className = "", children, disabled, ...rest }: SecondaryButtonProps) {
  return (
    <MotionButton
      disabled={disabled}
      className={`inline-flex min-h-11 items-center justify-center gap-2 rounded-full bg-surface-container-high px-5 py-2.5 text-sm font-medium text-on-surface shadow-card transition-colors duration-200 hover:bg-surface-bright disabled:pointer-events-none disabled:opacity-50 focus-ring-accent ${className}`.trim()}
      {...rest}
    >
      {children}
    </MotionButton>
  );
}
