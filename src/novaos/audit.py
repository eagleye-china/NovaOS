"""SQLite WAL 审计留痕：谁在何时确认了哪条指令（§8.4 / §9.7）。"""

from __future__ import annotations

import sqlite3

from novaos.models import CommandIntent, Confirmation

_SCHEMA = """
CREATE TABLE IF NOT EXISTS audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts REAL NOT NULL,
    command_id TEXT NOT NULL,
    slot_id INTEGER NOT NULL,
    action TEXT NOT NULL,
    operator TEXT NOT NULL,
    second_operator TEXT NOT NULL,
    plc_interlock_ok INTEGER NOT NULL,
    note TEXT NOT NULL DEFAULT ''
)
"""


class AuditLog:
    """只追加日志；``:memory:`` 用于测试与模拟，不落盘。"""

    def __init__(self, db_path: str = ":memory:") -> None:
        self._conn = sqlite3.connect(db_path)
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute(_SCHEMA)
        self._conn.commit()

    def record(
        self,
        intent: CommandIntent,
        *,
        timestamp: float,
        note: str = "",
    ) -> int:
        cursor = self._conn.execute(
            "INSERT INTO audit_log "
            "(ts, command_id, slot_id, action, operator, second_operator, "
            " plc_interlock_ok, note) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                timestamp,
                intent.command_id,
                intent.slot_id,
                intent.action,
                intent.operator,
                intent.second_operator,
                int(intent.plc_interlock_ok),
                note,
            ),
        )
        self._conn.commit()
        return int(cursor.lastrowid)

    def record_confirmation(self, confirmation: Confirmation) -> int:
        """双人确认独立留痕，便于厂方安全评审逐条回溯。"""
        cursor = self._conn.execute(
            "INSERT INTO audit_log "
            "(ts, command_id, slot_id, action, operator, second_operator, "
            " plc_interlock_ok, note) VALUES (?, ?, 0, 'dual_confirm', ?, ?, 0, '')",
            (
                confirmation.timestamp,
                confirmation.intent_id,
                confirmation.primary,
                confirmation.secondary,
            ),
        )
        self._conn.commit()
        return int(cursor.lastrowid)

    def query(self, limit: int = 50) -> list[tuple]:
        cursor = self._conn.execute(
            "SELECT id, ts, command_id, slot_id, action, operator, "
            "second_operator, plc_interlock_ok, note "
            "FROM audit_log ORDER BY id DESC LIMIT ?",
            (limit,),
        )
        return cursor.fetchall()

    def count(self) -> int:
        cursor = self._conn.execute("SELECT COUNT(*) FROM audit_log")
        return int(cursor.fetchone()[0])

    def close(self) -> None:
        self._conn.close()

    def __enter__(self) -> AuditLog:
        return self

    def __exit__(self, *_exc: object) -> None:
        self.close()
