from __future__ import annotations

from datetime import datetime, timezone
from app.db import db


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def _log(conn, kind: str, detail: str) -> None:
    conn.execute(
        "INSERT INTO events(at, kind, detail) VALUES (?,?,?)",
        (_now(), kind, detail),
    )


def list_devices():
    with db() as conn:
        rows = conn.execute(
            "SELECT d.id, d.name, d.model, d.online, v.version, v.fingerprint "
            "FROM devices d LEFT JOIN versions v ON v.device_id = d.id ORDER BY d.id"
        ).fetchall()
        return [dict(r) for r in rows]


def list_versions():
    with db() as conn:
        rows = conn.execute(
            "SELECT device_id, version, fingerprint FROM versions ORDER BY device_id"
        ).fetchall()
        return [dict(r) for r in rows]


def list_jobs():
    with db() as conn:
        rows = conn.execute(
            "SELECT id, device_id, from_version, to_version, status, resume_policy "
            "FROM patch_jobs ORDER BY id"
        ).fetchall()
        return [dict(r) for r in rows]


def get_job(job_id: str):
    with db() as conn:
        row = conn.execute(
            "SELECT id, device_id, from_version, to_version, status, resume_policy "
            "FROM patch_jobs WHERE id = ?",
            (job_id,),
        ).fetchone()
        return dict(row) if row else None


def list_chunks(job_id: str | None = None):
    with db() as conn:
        if job_id:
            rows = conn.execute(
                "SELECT job_id, seq, size_bytes, checksum, state FROM chunks "
                "WHERE job_id = ? ORDER BY seq",
                (job_id,),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT job_id, seq, size_bytes, checksum, state FROM chunks "
                "ORDER BY job_id, seq"
            ).fetchall()
        return [dict(r) for r in rows]


def list_staging():
    with db() as conn:
        rows = conn.execute(
            "SELECT job_id, bytes_stored, fingerprint, ready FROM staging ORDER BY job_id"
        ).fetchall()
        return [dict(r) for r in rows]


def list_policies():
    with db() as conn:
        rows = conn.execute("SELECT key, value FROM policies ORDER BY key").fetchall()
        return [dict(r) for r in rows]


def set_policy(key: str, value: str):
    with db() as conn:
        conn.execute(
            "INSERT INTO policies(key, value) VALUES (?,?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, value),
        )
        _log(conn, "策略变更", f"{key} → {value}")
        return {"key": key, "value": value}


def list_events(limit: int = 50):
    with db() as conn:
        rows = conn.execute(
            "SELECT id, at, kind, detail FROM events ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]


def version_compare():
    with db() as conn:
        rows = conn.execute(
            """
            SELECT j.id AS job_id, j.device_id, v.version AS device_version,
                   v.fingerprint AS device_fp, s.fingerprint AS staging_fp,
                   s.bytes_stored, s.ready, j.to_version
            FROM patch_jobs j
            LEFT JOIN versions v ON v.device_id = j.device_id
            LEFT JOIN staging s ON s.job_id = j.id
            ORDER BY j.id
            """
        ).fetchall()
        return [dict(r) for r in rows]


def verify_consistency():
    issues = []
    with db() as conn:
        for row in conn.execute(
            """
            SELECT j.id, j.status, s.ready, s.bytes_stored,
                   (SELECT COUNT(*) FROM chunks c WHERE c.job_id = j.id AND c.state = '已完成') AS done_n,
                   (SELECT COALESCE(SUM(size_bytes),0) FROM chunks c
                    WHERE c.job_id = j.id AND c.state = '已完成') AS done_bytes
            FROM patch_jobs j
            LEFT JOIN staging s ON s.job_id = j.id
            """
        ):
            job_id = row["id"]
            if row["status"] == "已完成" and not row["ready"]:
                issues.append(f"{job_id}：任务已完成但暂存未就绪")
            if row["done_bytes"] and row["bytes_stored"] is not None:
                if int(row["done_bytes"]) != int(row["bytes_stored"]):
                    issues.append(
                        f"{job_id}：已完成分片合计 {row['done_bytes']} 与暂存 {row['bytes_stored']} 不一致"
                    )
    return {"ok": len(issues) == 0, "issues": issues}


def advance_chunk(job_id: str):
    with db() as conn:
        row = conn.execute(
            "SELECT seq FROM chunks WHERE job_id = ? AND state != '已完成' ORDER BY seq LIMIT 1",
            (job_id,),
        ).fetchone()
        if not row:
            return {"ok": False, "message": "没有待下载分片"}
        seq = row["seq"]
        conn.execute(
            "UPDATE chunks SET state = '已完成' WHERE job_id = ? AND seq = ?",
            (job_id, seq),
        )
        total = conn.execute(
            "SELECT COALESCE(SUM(size_bytes),0) AS b FROM chunks WHERE job_id = ? AND state = '已完成'",
            (job_id,),
        ).fetchone()["b"]
        pending = conn.execute(
            "SELECT COUNT(*) AS c FROM chunks WHERE job_id = ? AND state != '已完成'",
            (job_id,),
        ).fetchone()["c"]
        ready = 1 if pending == 0 else 0
        fp = f"stg-{job_id}" if ready else None
        exists = conn.execute(
            "SELECT 1 FROM staging WHERE job_id = ?", (job_id,)
        ).fetchone()
        if exists:
            conn.execute(
                "UPDATE staging SET bytes_stored = ?, fingerprint = ?, ready = ? WHERE job_id = ?",
                (total, fp, ready, job_id),
            )
        else:
            conn.execute(
                "INSERT INTO staging(job_id, bytes_stored, fingerprint, ready) VALUES (?,?,?,?)",
                (job_id, total, fp, ready),
            )
        status = "已完成" if ready else "下载中"
        conn.execute(
            "UPDATE patch_jobs SET status = ? WHERE id = ?", (status, job_id)
        )
        _log(conn, "分片进度", f"{job_id} 第 {seq} 片完成")
        return {"ok": True, "job_id": job_id, "seq": seq, "status": status}


def set_resume_policy(job_id: str, policy: str):
    if policy not in ("续传", "作废"):
        return {"ok": False, "message": "策略只能是续传或作废"}
    with db() as conn:
        cur = conn.execute(
            "UPDATE patch_jobs SET resume_policy = ? WHERE id = ?",
            (policy, job_id),
        )
        if cur.rowcount == 0:
            return {"ok": False, "message": "任务不存在"}
        _log(conn, "续传选择", f"{job_id} → {policy}")
        return {"ok": True, "job_id": job_id, "resume_policy": policy}


def void_job(job_id: str):
    with db() as conn:
        job = conn.execute(
            "SELECT resume_policy FROM patch_jobs WHERE id = ?", (job_id,)
        ).fetchone()
        if not job:
            return {"ok": False, "message": "任务不存在"}
        conn.execute(
            "UPDATE patch_jobs SET status = '已作废' WHERE id = ?", (job_id,)
        )
        conn.execute("DELETE FROM staging WHERE job_id = ?", (job_id,))
        conn.execute(
            "UPDATE chunks SET state = '已作废' WHERE job_id = ? AND state != '已完成'",
            (job_id,),
        )
        _log(conn, "作废处理", f"{job_id} 已清空未完成分片与暂存")
        return {"ok": True, "job_id": job_id}
