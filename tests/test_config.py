"""配置校验：安全相关字段必须在启动期拒绝。"""

import pytest

from novaos.config import KioskConfig


def test_defaults() -> None:
    config = KioskConfig()
    assert config.slot_count == 500
    assert config.poll_interval_ms == 100
    assert config.role_token == "operator"
    assert config.default_page == "touch"
    assert config.auto_control is False


def test_role_pages() -> None:
    assert KioskConfig(role_token="director").default_page == "overview"
    assert KioskConfig(role_token="engineer").default_page == "analysis"


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("role_token", "guest"),
        ("slot_count", 0),
        ("poll_interval_ms", 9),
        ("alarm_debounce_ms", -1),
        ("hot_zone_mm", 14),
        ("auto_control", True),
    ],
)
def test_invalid_fields_rejected(field: str, value: object) -> None:
    with pytest.raises(ValueError):
        KioskConfig(**{field: value})
