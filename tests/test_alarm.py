"""告警三级、防抖、人工确认。"""

import pytest

from novaos.alarm import AlarmModel
from novaos.models import Alarm


def alarm(code: str = "OVER_VOLTAGE", timestamp: float = 0.0) -> Alarm:
    return Alarm(code=code, level="warning", slot_id=3, message="电压越限", timestamp=timestamp)


def test_add_and_pending() -> None:
    model = AlarmModel()
    assert model.add(alarm()) is True
    assert len(model.pending()) == 1
    assert model.pending()[0].message == "电压越限"


def test_debounce_suppresses_same_point() -> None:
    model = AlarmModel(debounce_ms=1000)
    assert model.add(alarm(timestamp=0.0)) is True
    assert model.add(alarm(timestamp=0.5)) is False
    assert model.add(alarm(timestamp=1.5)) is True
    assert len(model.all()) == 2


def test_ack_required_and_never_auto_expires() -> None:
    model = AlarmModel()
    model.add(alarm())
    assert not model.is_acknowledged(0)
    assert len(model.pending()) == 1
    model.ack(0, "engineer-02")
    assert model.is_acknowledged(0)
    assert model.acknowledged_by(0) == "engineer-02"
    assert model.pending() == []


def test_ack_rejects_bad_input() -> None:
    model = AlarmModel()
    with pytest.raises(IndexError):
        model.ack(0, "operator-01")
    model.add(alarm())
    with pytest.raises(ValueError):
        model.ack(0, "")


def test_invalid_level_rejected() -> None:
    model = AlarmModel()
    bad = Alarm(code="X", level="critical", slot_id=1, message="x", timestamp=0.0)
    with pytest.raises(ValueError, match="未知告警级别"):
        model.add(bad)
