import React from "react";
import { RotateCcw, RotateCw } from "lucide-react";
import { api, type Deployment, type DeploymentLog, type Health, type Step, type Version } from "../api";
import { DeploymentTimeline } from "../components/DeploymentTimeline";
import { HealthCheckPanel } from "../components/HealthCheckPanel";
import { LogsTable } from "../components/LogsTable";

export function DeploymentDetail({ deploymentId }: { deploymentId: number }) {
  const [deployment, setDeployment] = React.useState<Deployment | null>(null);
  const [steps, setSteps] = React.useState<Step[]>([]);
  const [health, setHealth] = React.useState<Health | null>(null);
  const [logs, setLogs] = React.useState<DeploymentLog[]>([]);
  const [versions, setVersions] = React.useState<Version[]>([]);

  async function load() {
    const deploymentResponse = await api.deployment(deploymentId);
    const [stepsResponse, healthResponse, logsResponse, versionsResponse] = await Promise.all([
      api.steps(deploymentId),
      api.health(deploymentId),
      api.logs(deploymentId),
      api.versions(deploymentResponse.app_id),
    ]);
    setDeployment(deploymentResponse);
    setSteps(stepsResponse);
    setHealth(healthResponse);
    setLogs(logsResponse);
    setVersions(versionsResponse);
  }

  React.useEffect(() => {
    load();
  }, [deploymentId]);

  async function retry() {
    await api.retry(deploymentId);
    await load();
  }

  async function rollback() {
    const target = versions.find((version) => version.id !== deployment?.version_id);
    if (!target) return;
    await api.rollback(deploymentId, target.id, "Health check failed due to elevated error rate");
    await load();
  }

  return (
    <div className="page">
      <header className="page-header">
        <div>
          <p>Deployment #{deploymentId}</p>
          <h1>
            Status <span className={`status-pill ${deployment?.status ?? "queued"}`}>{deployment?.status ?? "loading"}</span>
          </h1>
        </div>
        <div className="button-row">
          <button className="icon-text" onClick={retry} disabled={deployment?.status !== "failed"}>
            <RotateCw size={17} /> Retry
          </button>
          <button className="icon-text danger" onClick={rollback} disabled={!deployment || versions.length < 2}>
            <RotateCcw size={17} /> Rollback
          </button>
        </div>
      </header>

      <section className="detail-grid">
        <DeploymentTimeline steps={steps} />
        <HealthCheckPanel health={health} />
      </section>
      <LogsTable logs={logs} />
    </div>
  );
}
