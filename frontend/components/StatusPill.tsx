import { CheckCircle2, CircleAlert, ShieldAlert } from "lucide-react";

type Tone = "green" | "amber" | "red";

export function StatusPill({ tone, label }: { tone: Tone; label: string }) {
  const Icon = tone === "green" ? CheckCircle2 : tone === "amber" ? CircleAlert : ShieldAlert;
  return (
    <span className={`status ${tone}`}>
      <Icon size={14} />
      {label}
    </span>
  );
}
