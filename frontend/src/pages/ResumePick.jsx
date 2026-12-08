import { useEffect, useState } from "react";
import { api } from "../api";

export default function ResumePick() {
  const [rows, setRows] = useState([]);
  const [msg, setMsg] = useState("");
  const load = () => api.jobs().then(setRows).catch(console.error);
  useEffect(() => { load(); }, []);
  async function setPolicy(jobId, policy) {
    try {
      await api.setResume(jobId, policy);
      setMsg(`${jobId} 半截策略改为「${policy}」`);
      load();
    } catch (e) {
      setMsg(String(e.message || e));
    }
  }
  return (
    <div className="panel">
      <h2>续传选择</h2>
      <p className="muted">下载中断后，选择续传未完成分片，还是整单作废重来。</p>
      {msg && <p className="muted">{msg}</p>}
      <table>
        <thead>
          <tr><th>任务</th><th>状态</th><th>当前策略</th><th>操作</th></tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.id}>
              <td>{r.id}</td>
              <td>{r.status}</td>
              <td>{r.resume_policy}</td>
              <td>
                <div className="row">
                  <button type="button" onClick={() => setPolicy(r.id, "续传")}>续传</button>
                  <button type="button" className="secondary" onClick={() => setPolicy(r.id, "作废")}>偏向作废</button>
                </div>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
