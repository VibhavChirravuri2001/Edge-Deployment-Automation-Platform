import React from "react";
import { Rocket } from "lucide-react";
import { api, type Application, type Environment, type Version } from "../api";

export function CreateDeployment({ onCreated }: { onCreated: (id: number) => void }) {
  const [apps, setApps] = React.useState<Application[]>([]);
  const [versions, setVersions] = React.useState<Version[]>([]);
  const [environments, setEnvironments] = React.useState<Environment[]>([]);
  const [form, setForm] = React.useState({
    app_id: 0,
    version_id: 0,
    environment: "staging",
    strategy: "staged",
    requested_by: "vibhav",
    force_health_status: "success",
  });

  React.useEffect(() => {
    async function load() {
      const [appList, envList] = await Promise.all([api.apps(), api.environments()]);
      setApps(appList);
      setEnvironments(envList);
      if (appList[0]) {
        const appVersions = await api.versions(appList[0].id);
        setVersions(appVersions);
        setForm((current) => ({
          ...current,
          app_id: appList[0].id,
          version_id: appVersions[0]?.id ?? 0,
        }));
      }
    }
    load();
  }, []);

  async function selectApp(appId: number) {
    const appVersions = await api.versions(appId);
    setVersions(appVersions);
    setForm((current) => ({ ...current, app_id: appId, version_id: appVersions[0]?.id ?? 0 }));
  }

  async function submit(event: React.FormEvent) {
    event.preventDefault();
    const response = await api.deploy(form);
    onCreated(response.deployment_id);
  }

  return (
    <div className="page compact">
      <header className="page-header">
        <div>
          <p>Release Request</p>
          <h1>Create Deployment</h1>
        </div>
      </header>

      <form className="panel form-panel wide" onSubmit={submit}>
        <div className="panel-heading">
          <h2>Deployment Target</h2>
          <Rocket size={18} />
        </div>
        <label>
          Application
          <select value={form.app_id} onChange={(event) => selectApp(Number(event.target.value))}>
            {apps.map((app) => (
              <option key={app.id} value={app.id}>
                {app.name}
              </option>
            ))}
          </select>
        </label>
        <label>
          Version
          <select value={form.version_id} onChange={(event) => setForm({ ...form, version_id: Number(event.target.value) })}>
            {versions.map((version) => (
              <option key={version.id} value={version.id}>
                {version.version}
              </option>
            ))}
          </select>
        </label>
        <label>
          Environment
          <select value={form.environment} onChange={(event) => setForm({ ...form, environment: event.target.value })}>
            {["dev", "staging", "prod", ...environments.map((environment) => environment.name)].map((environment) => (
              <option key={environment} value={environment}>
                {environment}
              </option>
            ))}
          </select>
        </label>
        <label>
          Strategy
          <select value={form.strategy} onChange={(event) => setForm({ ...form, strategy: event.target.value })}>
            <option value="staged">staged</option>
            <option value="canary">canary</option>
            <option value="blue_green">blue_green</option>
          </select>
        </label>
        <label>
          Requested by
          <input value={form.requested_by} onChange={(event) => setForm({ ...form, requested_by: event.target.value })} />
        </label>
        <label>
          Simulation outcome
          <select
            value={form.force_health_status}
            onChange={(event) => setForm({ ...form, force_health_status: event.target.value })}
          >
            <option value="success">healthy deployment</option>
            <option value="failed">failed health check</option>
          </select>
        </label>
        <button type="submit">Deploy version</button>
      </form>
    </div>
  );
}
