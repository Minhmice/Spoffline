import type { ReactNode } from "react";

type EmptyStateProps = {
  title: string;
  description: string;
  icon?: ReactNode;
  action?: ReactNode;
  className?: string;
};

export function EmptyState({ title, description, icon, action, className = "" }: EmptyStateProps) {
  return (
    <section
      className={`flex flex-col items-center justify-center rounded-2xl bg-surface-container-low px-6 py-14 text-center ${className}`.trim()}
    >
      {icon ? (
        <div className="mb-4 flex h-14 w-14 items-center justify-center rounded-xl bg-surface-container-high text-on-surface-variant">
          {icon}
        </div>
      ) : null}
      <h3 className="font-headline text-xl font-semibold text-on-surface">{title}</h3>
      <p className="mt-2 max-w-md text-sm text-on-surface-variant">{description}</p>
      {action ? <div className="mt-6">{action}</div> : null}
    </section>
  );
}
