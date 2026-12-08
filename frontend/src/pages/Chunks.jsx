import { useEffect, useState } from "react";
import { api } from "../api";

export default function Chunks() {
  const [rows, setRows] = useState([]);
  const [msg, setMsg] = useState("");
  const load = () => api.chunks().then(setRows).catch(console.error);
  useEffect(() => { load(); }, []);
  async function advance(jobId) {
    try {
      const out = await api.advanceChunk(jobId);
      setMsg(`已推进 ${out.job_id} 第 ${out.seq} 片，状态 ${out.status}`);
      load();
    } catch (e) {
      setMsg(String(e.message || e));
    }
  }
  const jobs = [...new Set(rows.map((r) => r.job_id))];
  return (
    <div className="panel">
      <h2>分片下载</h2>
      <p className="muted">按序号下载并校验每一片。</p>
      <div className="row">
        {jobs.map((j) => (
          <button key={j} type="button" onClick={() => advance(j)}>推进 {j}</button>
        ))}
      </div>
      {msg && <p className="muted">{msg}</p>}
      <table>
        <thead>
          <tr><th>任务</th><th>序号</th><th>大小</th><th>校验和</th><th>状态</th></tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={`${r.job_id}-${r.seq}`}>
              <td>{r.job_id}</td>
              <td>{r.seq}</td>
              <td>{r.size_bytes}</td>
              <td>{r.checksum}</td>
              <td>{r.state}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
