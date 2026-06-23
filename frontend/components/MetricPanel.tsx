import type { ReactNode } from "react";

export function MetricPanel({
  label,
  value,
  icon
}: {
  label: string;
  value: string;
  icon: ReactNode;
}) {
  return (
    <section className="panel span-3">
      <div className="panel-head">
        <div className="metric">
          <span className="metric-label">{label}</span>
          <span className="metric-value">{value}</span>
        </div>
        {icon}
      </div>
    </section>
  );
}
