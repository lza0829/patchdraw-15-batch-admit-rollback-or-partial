import { useEffect, useState } from "react";
import { api } from "../api";

export default function Staging() {
  const [rows, setRows] = useState([]);
  useEffect(() => { api.staging().then(setRows).catch(console.error); }, []);
  return (
    <div className="panel">
      <h2>暂存区</h2>
      <p className="muted">已写入本地暂存的字节数、指纹与是否就绪。</p>
      <table>
        <thead>
          <tr><th>任务</th><th>已存字节</th><th>指纹</th><th>就绪</th></tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.job_id}>
              <td>{r.job_id}</td>
              <td>{r.bytes_stored}</td>
              <td>{r.fingerprint || "—"}</td>
              <td>{r.ready ? "是" : "否"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
