import type { ReactNode } from "react";

type PageContainerProps = {
  children: ReactNode;
  className?: string;
};

export function PageContainer({ children, className = "" }: PageContainerProps) {
  return (
    <div className={`mx-auto w-full max-w-6xl px-4 pb-20 pt-8 sm:px-6 lg:px-8 ${className}`.trim()}>
      {children}
    </div>
  );
}
