import { useEffect, useState } from "react";
import { api } from "../api";

export default function VoidAction() {
  const [rows, setRows] = useState([]);
  const [msg, setMsg] = useState("");
  const load = () => api.jobs().then(setRows).catch(console.error);
  useEffect(() => { load(); }, []);
  async function voidJob(jobId) {
    try {
      await api.voidJob(jobId);
      setMsg(`${jobId} 已作废，未完成分片与暂存已清理`);
      load();
    } catch (e) {
      setMsg(String(e.message || e));
    }
  }
  return (
    <div className="panel">
      <h2>作废处理</h2>
      <p className="muted">主动作废进行中的差分任务，并清理未完成内容。</p>
      {msg && <p className="muted">{msg}</p>}
      <table>
        <thead>
          <tr><th>任务</th><th>状态</th><th>半截策略</th><th>操作</th></tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.id}>
              <td>{r.id}</td>
              <td>{r.status}</td>
              <td>{r.resume_policy}</td>
              <td>
                <button
                  type="button"
                  className="secondary"
                  disabled={r.status === "已作废" || r.status === "已完成"}
                  onClick={() => voidJob(r.id)}
                >
                  作废
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
