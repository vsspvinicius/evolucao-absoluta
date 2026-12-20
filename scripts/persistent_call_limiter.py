"""SQLite-backed call quota reservations that survive runtime restarts.

A reservation is conservative: if the process dies before releasing or committing
it, it remains charged against capacity. This favors safety over availability.
"""
from __future__ import annotations

import sqlite3
import uuid
from contextlib import closing


class PersistentCallLimiter:
    def __init__(self, database_path):
        self.path = str(database_path)
        with closing(self._connect()) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS call_quota_usage (
                    scope TEXT PRIMARY KEY,
                    committed INTEGER NOT NULL DEFAULT 0 CHECK(committed >= 0)
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS call_quota_reservations (
                    token TEXT PRIMARY KEY,
                    scope TEXT NOT NULL,
                    created_at_utc TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
                )
            """)
            conn.execute("CREATE INDEX IF NOT EXISTS ix_call_quota_scope ON call_quota_reservations(scope)")

    def _connect(self):
        conn = sqlite3.connect(self.path, timeout=10, isolation_level=None)
        conn.row_factory = sqlite3.Row
        return conn

    def reserve(self, scope: str, limit: int) -> str | None:
        if not isinstance(scope, str) or not scope.strip():
            raise ValueError("Escopo de quota obrigatório.")
        if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
            raise ValueError("Limite deve ser inteiro positivo.")
        token = uuid.uuid4().hex
        with closing(self._connect()) as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                row = conn.execute(
                    "SELECT committed FROM call_quota_usage WHERE scope=?", (scope,)
                ).fetchone()
                committed = row["committed"] if row else 0
                reserved = conn.execute(
                    "SELECT COUNT(*) AS n FROM call_quota_reservations WHERE scope=?", (scope,)
                ).fetchone()["n"]
                if committed + reserved >= limit:
                    conn.rollback()
                    return None
                conn.execute(
                    "INSERT OR IGNORE INTO call_quota_usage(scope, committed) VALUES (?, 0)", (scope,)
                )
                conn.execute(
                    "INSERT INTO call_quota_reservations(token, scope) VALUES (?, ?)", (token, scope)
                )
                conn.commit()
                return token
            except Exception:
                conn.rollback()
                raise

    def commit(self, token: str) -> bool:
        with closing(self._connect()) as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                row = conn.execute(
                    "SELECT scope FROM call_quota_reservations WHERE token=?", (token,)
                ).fetchone()
                if row is None:
                    conn.rollback()
                    return False
                conn.execute(
                    "UPDATE call_quota_usage SET committed=committed+1 WHERE scope=?", (row["scope"],)
                )
                conn.execute("DELETE FROM call_quota_reservations WHERE token=?", (token,))
                conn.commit()
                return True
            except Exception:
                conn.rollback()
                raise

    def release(self, token: str) -> bool:
        with closing(self._connect()) as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                cursor = conn.execute(
                    "DELETE FROM call_quota_reservations WHERE token=?", (token,)
                )
                conn.commit()
                return cursor.rowcount == 1
            except Exception:
                conn.rollback()
                raise

    def snapshot(self, scope: str) -> dict:
        with closing(self._connect()) as conn:
            row = conn.execute(
                "SELECT committed FROM call_quota_usage WHERE scope=?", (scope,)
            ).fetchone()
            reserved = conn.execute(
                "SELECT COUNT(*) AS n FROM call_quota_reservations WHERE scope=?", (scope,)
            ).fetchone()["n"]
        return {"committed": row["committed"] if row else 0, "reserved": reserved}
