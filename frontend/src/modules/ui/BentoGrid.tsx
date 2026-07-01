"use client";
import React from "react";
import { SpotlightCard } from "./SpotlightCard";

export const BentoGrid = ({ children, className = "" }: { children: React.ReactNode, className?: string }) => {
  return (
    <div className={`grid grid-cols-1 md:grid-cols-3 gap-4 max-w-7xl mx-auto ${className}`}>
      {children}
    </div>
  );
};

export const BentoGridItem = ({
  className = "",
  title,
  description,
  header,
  icon,
}: {
  className?: string;
  title?: string | React.ReactNode;
  description?: string | React.ReactNode;
  header?: React.ReactNode;
  icon?: React.ReactNode;
}) => {
  return (
    <SpotlightCard className={`row-span-1 p-6 flex flex-col justify-between space-y-4 hover:border-teal-500/50 transition-colors ${className}`}>
      {header}
      <div className="group-hover:-translate-y-1 transition duration-200">
        <div className="flex items-center gap-2">
          {icon}
          <div className="font-semibold text-zinc-100">{title}</div>
        </div>
        <div className="font-normal text-zinc-400 text-sm mt-2">
          {description}
        </div>
      </div>
    </SpotlightCard>
  );
};
