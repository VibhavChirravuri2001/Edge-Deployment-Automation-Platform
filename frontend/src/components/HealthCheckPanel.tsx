import { Activity, AlertCircle, Gauge } from "lucide-react";
import type { Health } from "../api";

export function HealthCheckPanel({ health }: { health: Health | null }) {
  return (
    <section className="panel">
      <div className="panel-heading">
        <h2>Health Checks</h2>
        <span className={`status-pill ${health?.status ?? "warning"}`}>
          <Activity size={14} /> {health?.status ?? "pending"}
        </span>
      </div>
      <div className="health-list">
        {(health?.checks ?? []).map((check) => (
          <div className="health-row" key={check.name}>
            <Gauge size={18} />
            <strong>{check.name}</strong>
            <span>{check.value}</span>
            <small>limit {check.threshold}</small>
            <span className={`status-pill ${check.status === "failed" ? "failed" : "success"}`}>
              {check.status === "failed" && <AlertCircle size={14} />}
              {check.status}
            </span>
          </div>
        ))}
      </div>
    </section>
  );
}
