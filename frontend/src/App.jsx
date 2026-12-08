import { NavLink, Route, Routes } from "react-router-dom";
import Devices from "./pages/Devices";
import Versions from "./pages/Versions";
import Jobs from "./pages/Jobs";
import Chunks from "./pages/Chunks";
import Staging from "./pages/Staging";
import Checksum from "./pages/Checksum";
import ResumePick from "./pages/ResumePick";
import VoidAction from "./pages/VoidAction";
import Policy from "./pages/Policy";
import Events from "./pages/Events";
import Compare from "./pages/Compare";
import Verify from "./pages/Verify";

const NAV = [
  ["/", "设备一览"],
  ["/versions", "当前版本"],
  ["/jobs", "差分任务"],
  ["/chunks", "分片下载"],
  ["/staging", "暂存区"],
  ["/checksum", "校验结果"],
  ["/resume", "续传选择"],
  ["/void", "作废处理"],
  ["/policy", "下载策略"],
  ["/events", "操作流水"],
  ["/compare", "版本对读"],
  ["/verify", "核对结果"],
];

export default function App() {
  return (
    <div className="shell">
      <header className="hero">
        <h1>差汲</h1>
        <p>
          把差分固件按清单分片下载到本地暂存，校验通过后再与设备当前版本指纹对照。
          下载中断时，可以续传，也可以整单作废重来。
        </p>
        <span className="bar" />
      </header>
      <nav className="topnav">
        {NAV.map(([to, label]) => (
          <NavLink key={to} to={to} end={to === "/"}>
            {label}
          </NavLink>
        ))}
      </nav>
      <main>
        <Routes>
          <Route path="/" element={<Devices />} />
          <Route path="/versions" element={<Versions />} />
          <Route path="/jobs" element={<Jobs />} />
          <Route path="/chunks" element={<Chunks />} />
          <Route path="/staging" element={<Staging />} />
          <Route path="/checksum" element={<Checksum />} />
          <Route path="/resume" element={<ResumePick />} />
          <Route path="/void" element={<VoidAction />} />
          <Route path="/policy" element={<Policy />} />
          <Route path="/events" element={<Events />} />
          <Route path="/compare" element={<Compare />} />
          <Route path="/verify" element={<Verify />} />
        </Routes>
      </main>
    </div>
  );
}
