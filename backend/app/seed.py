from __future__ import annotations

from datetime import datetime, timezone
from app.db import db, init_schema


def seed_if_empty() -> None:
    with db() as conn:
        init_schema(conn)
        n = conn.execute("SELECT COUNT(*) AS c FROM devices").fetchone()["c"]
        if n:
            return
        devices = [
            ("dev-north-01", "北区网关甲", "GW-200", 1),
            ("dev-south-02", "南区网关乙", "GW-200", 1),
            ("dev-edge-03", "边缘盒丙", "EB-50", 1),
            ("dev-west-04", "西区继电器丁", "RL-10", 0),
            ("dev-lab-05", "实验室采集戊", "AC-8", 1),
            ("dev-roof-06", "屋顶传感己", "SN-3", 1),
        ]
        conn.executemany(
            "INSERT INTO devices(id, name, model, online) VALUES (?,?,?,?)",
            devices,
        )
        versions = [
            ("dev-north-01", "1.4.2", "fp-a14c2e"),
            ("dev-south-02", "1.4.0", "fp-b90d11"),
            ("dev-edge-03", "1.3.9", "fp-c77e01"),
            ("dev-west-04", "1.2.5", "fp-d12a90"),
            ("dev-lab-05", "1.5.0", "fp-e55b33"),
            ("dev-roof-06", "1.4.1", "fp-f08c44"),
        ]
        conn.executemany(
            "INSERT INTO versions(device_id, version, fingerprint) VALUES (?,?,?)",
            versions,
        )
        jobs = [
            ("job-delta-01", "dev-north-01", "1.4.2", "1.5.0", "下载中", "续传"),
            ("job-delta-02", "dev-south-02", "1.4.0", "1.5.0", "待开始", "作废"),
            ("job-delta-03", "dev-edge-03", "1.3.9", "1.4.2", "下载中", "续传"),
            ("job-delta-04", "dev-roof-06", "1.4.1", "1.5.0", "已完成", "续传"),
            ("job-delta-05", "dev-west-04", "1.2.5", "1.4.0", "已作废", "作废"),
        ]
        conn.executemany(
            "INSERT INTO patch_jobs(id, device_id, from_version, to_version, status, resume_policy) "
            "VALUES (?,?,?,?,?,?)",
            jobs,
        )
        chunks = [
            ("job-delta-01", 1, 262144, "ck-01a", "已完成"),
            ("job-delta-01", 2, 262144, "ck-01b", "已完成"),
            ("job-delta-01", 3, 180224, "ck-01c", "进行中"),
            ("job-delta-01", 4, 131072, "ck-01d", "未开始"),
            ("job-delta-02", 1, 262144, "ck-02a", "未开始"),
            ("job-delta-02", 2, 262144, "ck-02b", "未开始"),
            ("job-delta-02", 3, 200000, "ck-02c", "未开始"),
            ("job-delta-03", 1, 131072, "ck-03a", "已完成"),
            ("job-delta-03", 2, 131072, "ck-03b", "进行中"),
            ("job-delta-03", 3, 90000, "ck-03c", "未开始"),
            ("job-delta-04", 1, 200000, "ck-04a", "已完成"),
            ("job-delta-04", 2, 200000, "ck-04b", "已完成"),
            ("job-delta-05", 1, 100000, "ck-05a", "已作废"),
        ]
        conn.executemany(
            "INSERT INTO chunks(job_id, seq, size_bytes, checksum, state) VALUES (?,?,?,?,?)",
            chunks,
        )
        staging = [
            ("job-delta-01", 524288, None, 0),
            ("job-delta-03", 131072, None, 0),
            ("job-delta-04", 400000, "stg-job-delta-04", 1),
        ]
        conn.executemany(
            "INSERT INTO staging(job_id, bytes_stored, fingerprint, ready) VALUES (?,?,?,?)",
            staging,
        )
        policies = [
            ("half_fail", "续传"),
            ("checksum_strict", "开启"),
            ("max_parallel_chunks", "2"),
            ("idle_timeout_sec", "300"),
            ("staging_capacity_mb", "512"),
        ]
        conn.executemany("INSERT INTO policies(key, value) VALUES (?,?)", policies)
        now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        events = [
            (now, "创建任务", "为北区网关甲创建差分任务 job-delta-01"),
            (now, "分片进度", "job-delta-01 第 2 片校验通过"),
            (now, "创建任务", "为边缘盒丙创建差分任务 job-delta-03"),
            (now, "分片进度", "job-delta-03 第 1 片校验通过"),
            (now, "暂存就绪", "job-delta-04 暂存指纹 stg-job-delta-04"),
            (now, "作废处理", "job-delta-05 因设备离线整单作废"),
            (now, "策略变更", "checksum_strict 设为开启"),
        ]
        conn.executemany(
            "INSERT INTO events(at, kind, detail) VALUES (?,?,?)",
            events,
        )
