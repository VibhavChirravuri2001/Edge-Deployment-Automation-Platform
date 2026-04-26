import React from "react";
import ReactDOM from "react-dom/client";
import { Activity, Layers, Rocket, ServerCog } from "lucide-react";
import { Applications } from "./pages/Applications";
import { CreateDeployment } from "./pages/CreateDeployment";
import { Dashboard } from "./pages/Dashboard";
import { DeploymentDetail } from "./pages/DeploymentDetail";
import "./styles.css";

type Page = "dashboard" | "applications" | "create" | "detail";

function App() {
  const [page, setPage] = React.useState<Page>("dashboard");
  const [selectedDeploymentId, setSelectedDeploymentId] = React.useState<number>(1);

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <ServerCog size={28} />
          <div>
            <strong>Edge Deploy</strong>
            <span>Automation Platform</span>
          </div>
        </div>
        <button className={page === "dashboard" ? "active" : ""} onClick={() => setPage("dashboard")}>
          <Activity size={18} /> Dashboard
        </button>
        <button className={page === "applications" ? "active" : ""} onClick={() => setPage("applications")}>
          <Layers size={18} /> Applications
        </button>
        <button className={page === "create" ? "active" : ""} onClick={() => setPage("create")}>
          <Rocket size={18} /> Deploy
        </button>
      </aside>
      <main className="main-content">
        {page === "dashboard" && (
          <Dashboard
            onSelectDeployment={(id) => {
              setSelectedDeploymentId(id);
              setPage("detail");
            }}
          />
        )}
        {page === "applications" && <Applications />}
        {page === "create" && (
          <CreateDeployment
            onCreated={(id) => {
              setSelectedDeploymentId(id);
              setPage("detail");
            }}
          />
        )}
        {page === "detail" && <DeploymentDetail deploymentId={selectedDeploymentId} />}
      </main>
    </div>
  );
}

ReactDOM.createRoot(document.getElementById("root")!).render(<App />);
