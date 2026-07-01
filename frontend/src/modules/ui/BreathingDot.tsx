export const BreathingDot = ({ color = "bg-teal-400" }: { color?: string }) => {
  return (
    <span className="relative flex h-3 w-3">
      <span className={`animate-breathe absolute inline-flex h-full w-full rounded-full opacity-75 ${color}`}></span>
      <span className={`relative inline-flex rounded-full h-3 w-3 ${color}`}></span>
    </span>
  );
};
