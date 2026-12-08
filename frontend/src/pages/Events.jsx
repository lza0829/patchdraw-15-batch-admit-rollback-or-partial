import { useEffect, useState } from "react";
import { api } from "../api";

export default function Events() {
  const [rows, setRows] = useState([]);
  useEffect(() => { api.events().then(setRows).catch(console.error); }, []);
  return (
    <div className="panel">
      <h2>操作流水</h2>
      <p className="muted">创建任务、分片进度、策略变更与作废等记录。</p>
      <table>
        <thead><tr><th>时间</th><th>类型</th><th>说明</th></tr></thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.id}>
              <td>{r.at}</td>
              <td>{r.kind}</td>
              <td>{r.detail}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
