import type { ReactNode } from "react";

type PageHeaderProps = {
  title: string;
  subtitle?: string;
  action?: ReactNode;
  className?: string;
};

export function PageHeader({ title, subtitle, action, className = "" }: PageHeaderProps) {
  return (
    <header className={`mb-10 flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between ${className}`.trim()}>
      <div className="space-y-2">
        <h1 className="font-headline text-3xl font-bold tracking-[-0.02em] text-on-surface sm:text-4xl lg:text-5xl">
          {title}
        </h1>
        {subtitle ? <p className="max-w-3xl text-sm text-on-surface-variant sm:text-base">{subtitle}</p> : null}
      </div>
      {action ? <div className="shrink-0">{action}</div> : null}
    </header>
  );
}
