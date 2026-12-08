import { useEffect, useState } from "react";
import { api } from "../api";

export default function Compare() {
  const [rows, setRows] = useState([]);
  useEffect(() => { api.versionCompare().then(setRows).catch(console.error); }, []);
  return (
    <div className="panel">
      <h2>版本对读</h2>
      <p className="muted">设备当前指纹与暂存指纹并排查看，目标版本一并列出。</p>
      <table>
        <thead>
          <tr>
            <th>任务</th><th>设备</th><th>设备版本</th><th>设备指纹</th>
            <th>目标版本</th><th>暂存指纹</th><th>已存字节</th><th>就绪</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.job_id}>
              <td>{r.job_id}</td>
              <td>{r.device_id}</td>
              <td>{r.device_version}</td>
              <td>{r.device_fp}</td>
              <td>{r.to_version}</td>
              <td>{r.staging_fp || "—"}</td>
              <td>{r.bytes_stored ?? "—"}</td>
              <td>{r.ready ? "是" : "否"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
