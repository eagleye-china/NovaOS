"""审计留痕：双人确认与指令字段完整。"""

from novaos.audit import AuditLog
from novaos.models import CommandIntent, Confirmation


def intent() -> CommandIntent:
    return CommandIntent("CMD-9", 12, "降阳极", "operator-01", "engineer-02", True)


def test_record_and_query() -> None:
    with AuditLog(":memory:") as log:
        row_id = log.record(intent(), timestamp=1.0, note="试点")
        assert row_id == 1
        assert log.count() == 1
        row = log.query(1)[0]
        assert row[2] == "CMD-9"
        assert row[5] == "operator-01"
        assert row[6] == "engineer-02"
        assert row[8] == "试点"


def test_dual_confirmation_separately_recorded() -> None:
    with AuditLog(":memory:") as log:
        log.record(intent(), timestamp=1.0)
        log.record_confirmation(Confirmation("CMD-9", "operator-01", "engineer-02", 2.0))
        assert log.count() == 2
        actions = {row[4] for row in log.query(10)}
        assert "dual_confirm" in actions
