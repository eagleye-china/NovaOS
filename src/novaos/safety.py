"""三条安全铁律的可机检实现（§2.2，不可单方修订）。

1. 自治：本模块从不向下位机发送任何指令，只做本地判定。
2. 建议不执行：``assert_command_allowed`` 必须同时通过来源、双人确认、
   下位机联锁、链路状态四道检查。
3. 降级：``freeze_readings`` 在断连时保留旧值并显式标记，禁止自动下发。
"""

from __future__ import annotations

from novaos.constants import ALLOWED_COMMAND_SOURCES, DUAL_CONFIRM_REQUIRED
from novaos.models import CommandIntent, SlotReading


class SafetyViolationError(ValueError):
    """安全闸门拒绝；调用方必须终止该指令而非重试绕过。"""


def assert_no_auto_control(enabled: bool) -> None:
    """拒绝任何自动闭环配置（铁律 2 / ADR D9）。"""
    if enabled:
        msg = "AI 直控 / 自动闭环不在一期范围（§2.2 铁律 2）"
        raise SafetyViolationError(msg)


def assert_command_allowed(
    intent: CommandIntent,
    *,
    link_connected: bool,
    source: str,
) -> None:
    """下发前闸门。四项检查全部通过才返回，否则抛 ``SafetyViolationError``。

    ``source`` 必须是 ``operator_confirmed``；任何 ``auto`` / ``scheduled`` /
    ``ai`` 来源一律拒绝。双人确认与下位机联锁缺一不可——下位机侧校验优先级
    高于上位机确认（§9.8）。
    """
    if source not in ALLOWED_COMMAND_SOURCES:
        msg = f"拒绝指令来源 {source!r}：仅允许 {ALLOWED_COMMAND_SOURCES}"
        raise SafetyViolationError(msg)
    if DUAL_CONFIRM_REQUIRED and not intent.second_operator:
        msg = "高危操作须双人确认（§8.2）"
        raise SafetyViolationError(msg)
    if not intent.plc_interlock_ok:
        msg = "下位机联锁未通过，禁止下发（§9.8）"
        raise SafetyViolationError(msg)
    if not link_connected:
        msg = "通信中断，禁止下发（§8.4 断连保护铁律）"
        raise SafetyViolationError(msg)


def freeze_readings(
    readings: list[SlotReading] | tuple[SlotReading, ...],
    *,
    connected: bool,
) -> tuple[SlotReading, ...]:
    """断连时旧值冻结 + 断连标记；连通时原样返回。

    冻结不是「维持最后稳定值」的假象：返回的每份读数 ``link_ok=False``，
    UI 必须显示通信中断，且不得据此自动下发任何指令。
    """
    if connected:
        return tuple(readings)
    frozen = (
        SlotReading(
            slot_id=item.slot_id,
            voltage=item.voltage,
            timestamp=item.timestamp,
            link_ok=False,
        )
        for item in readings
    )
    return tuple(frozen)
