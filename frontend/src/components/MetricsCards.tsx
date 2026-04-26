import { AlertTriangle, CheckCircle2, Clock3, RotateCcw, Server } from "lucide-react";
import type { Metrics } from "../api";

export function MetricsCards({ metrics }: { metrics: Metrics | null }) {
  const cards = [
    { label: "Total Deployments", value: metrics?.total_deployments ?? 0, icon: Server },
    { label: "Successful", value: metrics?.successful_deployments ?? 0, icon: CheckCircle2 },
    { label: "Failure Rate", value: `${Math.round((metrics?.failure_rate ?? 0) * 100)}%`, icon: AlertTriangle },
    { label: "Avg Duration", value: `${metrics?.average_deployment_time_seconds ?? 0}s`, icon: Clock3 },
    { label: "Rollbacks", value: metrics?.rolled_back_deployments ?? 0, icon: RotateCcw },
  ];

  return (
    <section className="metrics-grid">
      {cards.map((card) => {
        const Icon = card.icon;
        return (
          <article className="metric-card" key={card.label}>
            <Icon size={21} />
            <span>{card.label}</span>
            <strong>{card.value}</strong>
          </article>
        );
      })}
    </section>
  );
}
