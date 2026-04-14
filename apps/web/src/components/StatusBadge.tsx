import { MotionBadge } from "@/components/motion/MotionBadge";

export type StatusBadgeTone = "idle" | "loading" | "done" | "error";

const toneStyles: Record<StatusBadgeTone, string> = {
  idle: "bg-surface-container-high text-on-surface-variant",
  loading: "bg-primary/15 text-primary",
  done: "bg-success/15 text-success",
  error: "bg-error/15 text-error",
};

const toneLabels: Record<StatusBadgeTone, string> = {
  idle: "Idle",
  loading: "Downloading",
  done: "Done",
  error: "Failed",
};

type StatusBadgeProps = {
  tone: StatusBadgeTone;
  label?: string;
  className?: string;
};

export function StatusBadge({ tone, label, className = "" }: StatusBadgeProps) {
  return (
    <MotionBadge
      className={`inline-flex items-center rounded-full px-2.5 py-1 text-xs font-medium ${toneStyles[tone]} ${className}`.trim()}
    >
      {label ?? toneLabels[tone]}
    </MotionBadge>
  );
}
