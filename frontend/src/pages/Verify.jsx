import { useEffect, useState } from "react";
import { api } from "../api";

export default function Verify() {
  const [data, setData] = useState(null);
  const load = () => api.verify().then(setData).catch(console.error);
  useEffect(() => { load(); }, []);
  return (
    <div className="panel">
      <h2>核对结果</h2>
      <p className="muted">检查任务状态、暂存就绪与已完成分片字节是否对齐。</p>
      <div className="row"><button type="button" onClick={load}>重新核对</button></div>
      {data && (
        <>
          <p className={data.ok ? "ok" : "bad"}>{data.ok ? "通过" : "存在问题"}</p>
          <ul>
            {(data.issues || []).map((x, i) => (
              <li key={i}>{x}</li>
            ))}
          </ul>
          {!data.issues?.length && <p className="muted">没有发现问题。</p>}
        </>
      )}
    </div>
  );
}
