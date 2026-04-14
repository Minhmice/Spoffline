"use client";

import { motion, useReducedMotion, type HTMLMotionProps } from "framer-motion";
import type { ReactNode } from "react";

type MotionListProps = {
  className?: string;
  children: ReactNode;
  staggerMs?: number;
};

export function MotionList({ className = "", children, staggerMs = 30 }: MotionListProps) {
  const reducedMotion = useReducedMotion();

  return (
    <motion.div
      className={className}
      initial="hidden"
      animate="visible"
      variants={{
        hidden: {},
        visible: {
          transition: reducedMotion ? undefined : { staggerChildren: staggerMs / 1000 },
        },
      }}
    >
      {children}
    </motion.div>
  );
}

type MotionListItemProps = HTMLMotionProps<"div">;

export function MotionListItem({ className = "", children, ...rest }: MotionListItemProps) {
  const reducedMotion = useReducedMotion();

  return (
    <motion.div
      className={className}
      variants={{
        hidden: { opacity: 0, y: reducedMotion ? 0 : 10 },
        visible: {
          opacity: 1,
          y: 0,
          transition: reducedMotion ? { duration: 0.01 } : { duration: 0.26, ease: [0.22, 1, 0.36, 1] },
        },
      }}
      {...rest}
    >
      {children}
    </motion.div>
  );
}
