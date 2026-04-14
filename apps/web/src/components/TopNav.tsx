"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import type { ReactNode } from "react";
import { motion, useReducedMotion } from "framer-motion";

export type TopNavItem = {
  key: string;
  label: string;
  active?: boolean;
  onClick?: () => void;
  href?: string;
};

type TopNavProps = {
  brand?: ReactNode;
  items: TopNavItem[];
  rightSlot?: ReactNode;
  className?: string;
};

export function TopNav({
  brand = <span className="text-sm font-semibold tracking-tight text-on-surface">Spoffline</span>,
  items,
  rightSlot,
  className = "",
}: TopNavProps) {
  const reducedMotion = useReducedMotion();
  const pathname = usePathname();

  return (
    <nav className={`sticky top-4 z-50 mx-4 mt-4 sm:mx-6 lg:mx-8 ${className}`.trim()} aria-label="Primary navigation">
      <div className="mx-auto flex w-full max-w-6xl items-center gap-3 rounded-2xl bg-surface-glass px-3 py-2 shadow-floating backdrop-blur-xl sm:px-4">
        <div className="hidden sm:block">{brand}</div>
        <ul className="flex min-w-0 flex-1 items-center gap-1 overflow-x-auto sm:gap-2">
          {items.map((item) => {
            const isActive = item.active ?? (item.href ? pathname === item.href : false);
            const content = (
              <span className="relative inline-flex items-center justify-center">
                {item.label}
                {isActive ? (
                  reducedMotion ? (
                    <span className="absolute -bottom-1 inset-x-0 mx-auto h-0.5 w-[calc(100%-6px)] rounded-full bg-primary" />
                  ) : (
                    <motion.span
                      layoutId="topnav-active-indicator"
                      className="absolute -bottom-1 inset-x-0 mx-auto h-0.5 w-[calc(100%-6px)] rounded-full bg-primary"
                      transition={{ type: "spring", stiffness: 420, damping: 34 }}
                    />
                  )
                ) : null}
              </span>
            );

            const classes = `inline-flex min-h-10 items-center rounded-xl px-3 py-2 text-sm font-medium transition-colors duration-200 focus-ring-accent ${
              isActive
                ? "text-on-surface"
                : "text-on-surface-variant hover:text-on-surface hover:bg-surface-container-high"
            }`;

            return (
              <li key={item.key}>
                {item.href ? (
                  <Link className={`${classes} cursor-pointer`} href={item.href} onClick={item.onClick}>
                    {content}
                  </Link>
                ) : (
                  <button type="button" className={`${classes} cursor-pointer`} onClick={item.onClick}>
                    {content}
                  </button>
                )}
              </li>
            );
          })}
        </ul>
        {rightSlot ? <div className="shrink-0">{rightSlot}</div> : null}
      </div>
    </nav>
  );
}
