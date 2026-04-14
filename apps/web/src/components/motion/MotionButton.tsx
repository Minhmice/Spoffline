"use client";

import { motion, useReducedMotion, type HTMLMotionProps } from "framer-motion";

export type MotionButtonProps = HTMLMotionProps<"button">;

export function MotionButton({ className = "", children, type = "button", ...rest }: MotionButtonProps) {
  const reducedMotion = useReducedMotion();

  return (
    <motion.button
      type={type}
      className={className}
      whileHover={reducedMotion ? undefined : { y: -1 }}
      whileTap={reducedMotion ? undefined : { scale: 0.985 }}
      transition={{ type: "spring", stiffness: 450, damping: 30 }}
      {...rest}
    >
      {children}
    </motion.button>
  );
}
