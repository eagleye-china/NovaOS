"""三条安全铁律：拒绝路径比通过路径更重要。"""

import pytest

from novaos.models import CommandIntent, SlotReading
from novaos.safety import (
    SafetyViolationError,
    assert_command_allowed,
    assert_no_auto_control,
    freeze_readings,
)


def valid_intent() -> CommandIntent:
    return CommandIntent(
        command_id="T-1",
        slot_id=7,
        action="出铝",
        operator="operator-01",
        second_operator="engineer-02",
        plc_interlock_ok=True,
    )


def test_valid_command_passes() -> None:
    assert_command_allowed(valid_intent(), link_connected=True, source="operator_confirmed")


@pytest.mark.parametrize("source", ["auto", "scheduled", "ai", "api"])
def test_non_operator_source_rejected(source: str) -> None:
    with pytest.raises(SafetyViolationError, match="拒绝指令来源"):
        assert_command_allowed(valid_intent(), link_connected=True, source=source)


def test_missing_dual_confirm_rejected() -> None:
    intent = CommandIntent("T-2", 7, "打壳", "operator-01")
    with pytest.raises(SafetyViolationError, match="双人确认"):
        assert_command_allowed(intent, link_connected=True, source="operator_confirmed")


def test_plc_interlock_rejected() -> None:
    intent = CommandIntent("T-3", 7, "降阳极", "operator-01", "engineer-02", False)
    with pytest.raises(SafetyViolationError, match="联锁"):
        assert_command_allowed(intent, link_connected=True, source="operator_confirmed")


def test_disconnected_link_rejected() -> None:
    with pytest.raises(SafetyViolationError, match="通信中断"):
        assert_command_allowed(valid_intent(), link_connected=False, source="operator_confirmed")


def test_auto_control_config_rejected() -> None:
    with pytest.raises(SafetyViolationError, match="自动闭环"):
        assert_no_auto_control(True)
    assert_no_auto_control(False)


def test_freeze_readings_marks_every_sample() -> None:
    readings = [SlotReading(1, 4.0, 0.0), SlotReading(2, 4.1, 0.0)]
    live = freeze_readings(readings, connected=True)
    frozen = freeze_readings(readings, connected=False)
    assert all(item.status == "live" for item in live)
    assert all(item.status == "frozen" for item in frozen)
    assert all(not item.link_ok for item in frozen)
    assert [item.slot_id for item in frozen] == [1, 2]
