import React from "react";
import { RefreshCw } from "lucide-react";
import { api, type Deployment, type Metrics } from "../api";
import { MetricsCards } from "../components/MetricsCards";

export function Dashboard({ onSelectDeployment }: { onSelectDeployment: (id: number) => void }) {
  const [metrics, setMetrics] = React.useState<Metrics | null>(null);
  const [deployments, setDeployments] = React.useState<Deployment[]>([]);

  async function load() {
    const [metricsResponse, deploymentsResponse] = await Promise.all([api.metrics(), api.deployments()]);
    setMetrics(metricsResponse);
    setDeployments(deploymentsResponse);
  }

  React.useEffect(() => {
    load();
  }, []);

  return (
    <div className="page">
      <header className="page-header">
        <div>
          <p>Release Operations</p>
          <h1>Deployment Dashboard</h1>
        </div>
        <button className="icon-button" onClick={load} title="Refresh deployments">
          <RefreshCw size={18} />
        </button>
      </header>

      <MetricsCards metrics={metrics} />

      <section className="panel">
        <div className="panel-heading">
          <h2>Recent Deployments</h2>
        </div>
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>App</th>
              <th>Version</th>
              <th>Environment</th>
              <th>Status</th>
              <th>Started</th>
              <th>Duration</th>
            </tr>
          </thead>
          <tbody>
            {deployments.map((deployment) => {
              const duration =
                deployment.started_at && deployment.completed_at
                  ? `${Math.round((Date.parse(deployment.completed_at) - Date.parse(deployment.started_at)) / 1000)}s`
                  : "queued";
              return (
                <tr key={deployment.id} onClick={() => onSelectDeployment(deployment.id)}>
                  <td>#{deployment.id}</td>
                  <td>{deployment.app_id}</td>
                  <td>{deployment.version_id}</td>
                  <td>{deployment.environment_id}</td>
                  <td>
                    <span className={`status-pill ${deployment.status}`}>{deployment.status}</span>
                  </td>
                  <td>{deployment.started_at ? new Date(deployment.started_at).toLocaleString() : "Not started"}</td>
                  <td>{duration}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </section>
    </div>
  );
}
