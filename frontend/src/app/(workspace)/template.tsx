"use client";

import { motion } from "framer-motion";

const SPRING_TRANSITION = { 
  type: "spring", 
  stiffness: 75, 
  damping: 16, 
  mass: 0.8 
} as const;

export default function WorkspaceTemplate({ children }: { children: React.ReactNode }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 28 }}
      animate={{ opacity: 1, y: 0 }}
      transition={SPRING_TRANSITION}
    >
      {children}
    </motion.div>
  );
}
