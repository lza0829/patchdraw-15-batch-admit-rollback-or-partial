import { useEffect, useState } from "react";
import { api } from "../api";

export default function Jobs() {
  const [rows, setRows] = useState([]);
  const load = () => api.jobs().then(setRows).catch(console.error);
  useEffect(() => { load(); }, []);
  return (
    <div className="panel">
      <h2>差分任务</h2>
      <p className="muted">从旧版本到新版本的差分下载任务。</p>
      <table>
        <thead>
          <tr><th>任务</th><th>设备</th><th>从</th><th>到</th><th>状态</th><th>半截策略</th></tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.id}>
              <td>{r.id}</td>
              <td>{r.device_id}</td>
              <td>{r.from_version}</td>
              <td>{r.to_version}</td>
              <td><span className="pill">{r.status}</span></td>
              <td>{r.resume_policy}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <div className="row"><button type="button" className="secondary" onClick={load}>刷新</button></div>
    </div>
  );
}
