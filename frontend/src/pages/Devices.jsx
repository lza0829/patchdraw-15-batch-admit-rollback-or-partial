import { useEffect, useState } from "react";
import { api } from "../api";

export default function Devices() {
  const [rows, setRows] = useState([]);
  useEffect(() => { api.devices().then(setRows).catch(console.error); }, []);
  return (
    <div className="panel">
      <h2>设备一览</h2>
      <p className="muted">接入差分下载的设备及其在线状态。</p>
      <table>
        <thead>
          <tr><th>编号</th><th>名称</th><th>型号</th><th>在线</th><th>当前版本</th><th>指纹</th></tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.id}>
              <td>{r.id}</td>
              <td>{r.name}</td>
              <td>{r.model}</td>
              <td>{r.online ? "是" : "否"}</td>
              <td>{r.version || "—"}</td>
              <td>{r.fingerprint || "—"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
