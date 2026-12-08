from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from app.config import DB_PATH


def _connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def db():
    conn = _connect()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(
        '''
        CREATE TABLE IF NOT EXISTS devices (
          id TEXT PRIMARY KEY,
          name TEXT NOT NULL,
          model TEXT NOT NULL,
          online INTEGER NOT NULL DEFAULT 1
        );
        CREATE TABLE IF NOT EXISTS versions (
          device_id TEXT NOT NULL,
          version TEXT NOT NULL,
          fingerprint TEXT NOT NULL,
          PRIMARY KEY (device_id),
          FOREIGN KEY (device_id) REFERENCES devices(id)
        );
        CREATE TABLE IF NOT EXISTS patch_jobs (
          id TEXT PRIMARY KEY,
          device_id TEXT NOT NULL,
          from_version TEXT NOT NULL,
          to_version TEXT NOT NULL,
          status TEXT NOT NULL,
          resume_policy TEXT NOT NULL DEFAULT "续传",
          FOREIGN KEY (device_id) REFERENCES devices(id)
        );
        CREATE TABLE IF NOT EXISTS chunks (
          job_id TEXT NOT NULL,
          seq INTEGER NOT NULL,
          size_bytes INTEGER NOT NULL,
          checksum TEXT NOT NULL,
          state TEXT NOT NULL,
          PRIMARY KEY (job_id, seq),
          FOREIGN KEY (job_id) REFERENCES patch_jobs(id)
        );
        CREATE TABLE IF NOT EXISTS staging (
          job_id TEXT PRIMARY KEY,
          bytes_stored INTEGER NOT NULL,
          fingerprint TEXT,
          ready INTEGER NOT NULL DEFAULT 0,
          FOREIGN KEY (job_id) REFERENCES patch_jobs(id)
        );
        CREATE TABLE IF NOT EXISTS policies (
          key TEXT PRIMARY KEY,
          value TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS events (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          at TEXT NOT NULL,
          kind TEXT NOT NULL,
          detail TEXT NOT NULL
        );
        '''
    )
