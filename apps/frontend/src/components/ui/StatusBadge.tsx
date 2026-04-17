interface StatusBadgeProps {
  label: string;
  tone?: "good" | "warn" | "info";
}

const toneClasses: Record<NonNullable<StatusBadgeProps["tone"]>, string> = {
  good: "bg-emerald-100 text-emerald-700",
  warn: "bg-amber-100 text-amber-700",
  info: "bg-sky-100 text-sky-700",
};

export const StatusBadge = ({ label, tone = "info" }: StatusBadgeProps) => (
  <span className={`rounded-full px-3 py-1 text-xs font-semibold uppercase tracking-wide ${toneClasses[tone]}`}>
    {label}
  </span>
);
