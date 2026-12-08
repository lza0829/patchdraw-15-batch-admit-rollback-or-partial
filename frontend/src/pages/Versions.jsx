import { useEffect, useState } from "react";
import { api } from "../api";

export default function Versions() {
  const [rows, setRows] = useState([]);
  useEffect(() => { api.versions().then(setRows).catch(console.error); }, []);
  return (
    <div className="panel">
      <h2>当前版本</h2>
      <p className="muted">每台设备此刻运行的版本号与指纹。</p>
      <table>
        <thead><tr><th>设备</th><th>版本</th><th>指纹</th></tr></thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.device_id}>
              <td>{r.device_id}</td>
              <td>{r.version}</td>
              <td>{r.fingerprint}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
