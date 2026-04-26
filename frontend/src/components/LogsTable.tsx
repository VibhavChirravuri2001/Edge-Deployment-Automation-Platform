import type { DeploymentLog } from "../api";

export function LogsTable({ logs }: { logs: DeploymentLog[] }) {
  return (
    <section className="panel">
      <div className="panel-heading">
        <h2>Deployment Logs</h2>
      </div>
      <table>
        <thead>
          <tr>
            <th>Time</th>
            <th>Level</th>
            <th>Message</th>
          </tr>
        </thead>
        <tbody>
          {logs.map((log) => (
            <tr key={log.id}>
              <td>{new Date(log.created_at).toLocaleTimeString()}</td>
              <td>
                <span className={`log-level ${log.level?.toLowerCase()}`}>{log.level}</span>
              </td>
              <td>{log.message}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}
