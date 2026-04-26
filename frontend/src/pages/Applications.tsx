import React from "react";
import { Plus, Tag } from "lucide-react";
import { api, type Application, type Version } from "../api";

export function Applications() {
  const [apps, setApps] = React.useState<Application[]>([]);
  const [versions, setVersions] = React.useState<Record<number, Version[]>>({});
  const [appForm, setAppForm] = React.useState({
    name: "image-optimizer-cloudlet",
    owner: "platform-team",
    description: "Optimizes image delivery rules at edge locations",
  });
  const [versionForm, setVersionForm] = React.useState({
    appId: 0,
    version: "1.1.0",
    release_notes: "Adds cache rule validation and faster config parsing",
    artifact_url: "docker://image-optimizer-cloudlet:1.1.0",
  });

  async function load() {
    const appList = await api.apps();
    setApps(appList);
    if (appList[0] && versionForm.appId === 0) {
      setVersionForm((current) => ({ ...current, appId: appList[0].id }));
    }
    const versionPairs = await Promise.all(appList.map(async (app) => [app.id, await api.versions(app.id)] as const));
    setVersions(Object.fromEntries(versionPairs));
  }

  React.useEffect(() => {
    load();
  }, []);

  async function createApp(event: React.FormEvent) {
    event.preventDefault();
    await api.createApp(appForm);
    await load();
  }

  async function createVersion(event: React.FormEvent) {
    event.preventDefault();
    await api.createVersion(versionForm.appId, {
      version: versionForm.version,
      release_notes: versionForm.release_notes,
      artifact_url: versionForm.artifact_url,
    });
    await load();
  }

  return (
    <div className="page">
      <header className="page-header">
        <div>
          <p>Inventory</p>
          <h1>Applications</h1>
        </div>
      </header>

      <section className="split">
        <form className="panel form-panel" onSubmit={createApp}>
          <div className="panel-heading">
            <h2>Create App</h2>
            <Plus size={18} />
          </div>
          <input value={appForm.name} onChange={(event) => setAppForm({ ...appForm, name: event.target.value })} />
          <input value={appForm.owner} onChange={(event) => setAppForm({ ...appForm, owner: event.target.value })} />
          <textarea
            value={appForm.description}
            onChange={(event) => setAppForm({ ...appForm, description: event.target.value })}
          />
          <button type="submit">Create app</button>
        </form>

        <form className="panel form-panel" onSubmit={createVersion}>
          <div className="panel-heading">
            <h2>Create Version</h2>
            <Tag size={18} />
          </div>
          <select
            value={versionForm.appId}
            onChange={(event) => setVersionForm({ ...versionForm, appId: Number(event.target.value) })}
          >
            <option value={0}>Select app</option>
            {apps.map((app) => (
              <option value={app.id} key={app.id}>
                {app.name}
              </option>
            ))}
          </select>
          <input value={versionForm.version} onChange={(event) => setVersionForm({ ...versionForm, version: event.target.value })} />
          <input
            value={versionForm.artifact_url}
            onChange={(event) => setVersionForm({ ...versionForm, artifact_url: event.target.value })}
          />
          <textarea
            value={versionForm.release_notes}
            onChange={(event) => setVersionForm({ ...versionForm, release_notes: event.target.value })}
          />
          <button type="submit">Create version</button>
        </form>
      </section>

      <section className="app-list">
        {apps.map((app) => (
          <article className="app-card" key={app.id}>
            <div>
              <h2>{app.name}</h2>
              <span>{app.owner}</span>
            </div>
            <p>{app.description}</p>
            <footer>
              <span className="status-pill active">{app.status}</span>
              <span>Latest: {versions[app.id]?.[0]?.version ?? "none"}</span>
              <span>Active environments: dev, staging, prod</span>
            </footer>
          </article>
        ))}
      </section>
    </div>
  );
}
