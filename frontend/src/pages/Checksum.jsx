import { useEffect, useState } from "react";
import { api } from "../api";

export default function Checksum() {
  const [rows, setRows] = useState([]);
  useEffect(() => { api.chunks().then(setRows).catch(console.error); }, []);
  return (
    <div className="panel">
      <h2>校验结果</h2>
      <p className="muted">各分片校验和与完成状态，供下载后核对。</p>
      <table>
        <thead>
          <tr><th>任务</th><th>序号</th><th>校验和</th><th>状态</th></tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={`${r.job_id}-${r.seq}`}>
              <td>{r.job_id}</td>
              <td>{r.seq}</td>
              <td>{r.checksum}</td>
              <td className={r.state === "已完成" ? "ok" : ""}>{r.state}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
