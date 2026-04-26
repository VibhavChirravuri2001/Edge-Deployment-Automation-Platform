import { CheckCircle2, CircleDashed, Loader2, XCircle } from "lucide-react";
import type { Step } from "../api";

function iconFor(status: string) {
  if (status === "success") return <CheckCircle2 size={18} />;
  if (status === "failed") return <XCircle size={18} />;
  if (status === "running") return <Loader2 size={18} />;
  return <CircleDashed size={18} />;
}

export function DeploymentTimeline({ steps }: { steps: Step[] }) {
  return (
    <section className="panel">
      <div className="panel-heading">
        <h2>Step Timeline</h2>
      </div>
      <div className="timeline">
        {steps.map((step) => (
          <div className={`timeline-step ${step.status}`} key={step.id}>
            {iconFor(step.status)}
            <div>
              <strong>{step.step_name}</strong>
              <span>{step.error_message ?? step.status}</span>
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}
