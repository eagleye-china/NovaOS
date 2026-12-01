"""三级告警：防抖抑制、不可自动消失、人工 ack（§8.4 HMI 契约）。"""

from __future__ import annotations

from dataclasses import dataclass, field

from novaos.constants import ALARM_LEVELS
from novaos.models import Alarm


@dataclass
class AlarmModel:
    """同一点位同一 code 在防抖窗口内只入列一次，抑制告警风暴。"""

    debounce_ms: int = 1000
    _items: list[Alarm] = field(default_factory=list)
    _last_seen: dict[tuple[int, str], float] = field(default_factory=dict)
    _ack_by: dict[int, str] = field(default_factory=dict)

    def add(self, alarm: Alarm) -> bool:
        """返回 True 表示新告警入列，False 表示被防抖抑制。"""
        if alarm.level not in ALARM_LEVELS:
            msg = f"未知告警级别：{alarm.level!r}，允许值={ALARM_LEVELS}"
            raise ValueError(msg)
        key = (alarm.slot_id, alarm.code)
        previous = self._last_seen.get(key)
        if previous is not None and (alarm.timestamp - previous) * 1000 < self.debounce_ms:
            return False
        self._last_seen[key] = alarm.timestamp
        self._items.append(alarm)
        return True

    def ack(self, index: int, operator: str) -> None:
        """人工确认；索引越界立即失败，避免静默吞掉确认动作。"""
        if index < 0 or index >= len(self._items):
            msg = f"告警索引越界：{index}"
            raise IndexError(msg)
        if not operator:
            msg = "确认人不得为空"
            raise ValueError(msg)
        self._ack_by[index] = operator

    def is_acknowledged(self, index: int) -> bool:
        return index in self._ack_by

    def acknowledged_by(self, index: int) -> str:
        return self._ack_by.get(index, "")

    def pending(self) -> list[Alarm]:
        """未确认告警；告警只能靠人工 ack 退场，无自动消失逻辑。"""
        return [item for index, item in enumerate(self._items) if index not in self._ack_by]

    def all(self) -> list[Alarm]:
        return list(self._items)
