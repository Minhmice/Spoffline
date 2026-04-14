"use client";

import { MotionButton, type MotionButtonProps } from "@/components/motion/MotionButton";

type PrimaryButtonProps = MotionButtonProps;

export function PrimaryButton({ className = "", children, disabled, ...rest }: PrimaryButtonProps) {
  return (
    <MotionButton
      disabled={disabled}
      className={`inline-flex min-h-11 items-center justify-center gap-2 rounded-full bg-gradient-to-br from-primary to-primary-dim px-5 py-2.5 text-sm font-semibold text-on-primary shadow-primary-soft transition-colors duration-200 hover:brightness-[1.04] disabled:pointer-events-none disabled:opacity-50 focus-ring-accent ${className}`.trim()}
      {...rest}
    >
      {children}
    </MotionButton>
  );
}
