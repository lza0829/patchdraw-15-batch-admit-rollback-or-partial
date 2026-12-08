import { useEffect, useState } from "react";
import { api } from "../api";

export default function Policy() {
  const [rows, setRows] = useState([]);
  const [msg, setMsg] = useState("");
  const load = () => api.policies().then(setRows).catch(console.error);
  useEffect(() => { load(); }, []);
  async function flipHalf() {
    const cur = rows.find((r) => r.key === "half_fail");
    const next = cur?.value === "续传" ? "作废" : "续传";
    await api.setPolicy("half_fail", next);
    setMsg(`默认半截失败策略 → ${next}`);
    load();
  }
  return (
    <div className="panel">
      <h2>下载策略</h2>
      <p className="muted">全局默认：半截失败怎么处理、是否严格校验、并行分片数。</p>
      <div className="row">
        <button type="button" onClick={flipHalf}>切换默认半截策略</button>
      </div>
      {msg && <p className="muted">{msg}</p>}
      <table>
        <thead><tr><th>项</th><th>值</th></tr></thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.key}><td>{r.key}</td><td>{r.value}</td></tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
