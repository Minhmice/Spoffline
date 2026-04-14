import type { ReactNode } from "react";
import { MotionCard } from "@/components/motion/MotionCard";

type CardSectionProps = {
  title?: string;
  description?: string;
  action?: ReactNode;
  children: ReactNode;
  className?: string;
  interactive?: boolean;
};

export function CardSection({
  title,
  description,
  action,
  children,
  className = "",
  interactive = false,
}: CardSectionProps) {
  return (
    <MotionCard
      interactive={interactive}
      className={`rounded-2xl bg-surface-container p-5 shadow-card sm:p-6 ${className}`.trim()}
    >
      {title || description || action ? (
        <header className="mb-4 flex flex-col gap-2 sm:flex-row sm:items-end sm:justify-between">
          <div className="space-y-1">
            {title ? <h2 className="text-lg font-semibold text-on-surface">{title}</h2> : null}
            {description ? <p className="text-sm text-on-surface-variant">{description}</p> : null}
          </div>
          {action ? <div className="shrink-0">{action}</div> : null}
        </header>
      ) : null}
      {children}
    </MotionCard>
  );
}
