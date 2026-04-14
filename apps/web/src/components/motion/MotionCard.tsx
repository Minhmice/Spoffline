"use client";

import { motion, useReducedMotion, type HTMLMotionProps } from "framer-motion";

type MotionCardProps = HTMLMotionProps<"div"> & {
  interactive?: boolean;
};

export function MotionCard({
  className = "",
  children,
  interactive = false,
  ...rest
}: MotionCardProps) {
  const reducedMotion = useReducedMotion();

  return (
    <motion.div
      className={`${interactive ? "cursor-pointer" : ""} ${className}`.trim()}
      whileHover={
        interactive && !reducedMotion
          ? { y: -3, boxShadow: "0 20px 44px rgba(0,0,0,0.42)" }
          : undefined
      }
      whileTap={interactive && !reducedMotion ? { scale: 0.995 } : undefined}
      transition={{ type: "spring", stiffness: 380, damping: 30 }}
      {...rest}
    >
      {children}
    </motion.div>
  );
}
