"""领域模型：采集样本、告警、指令意图、确认记录。

数据面与 UI 之间只传这些不可变值对象；QML 主线程不做协议解析（ADR D8）。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

AlarmLevel = Literal["error", "warning", "notice"]


@dataclass(frozen=True)
class SlotReading:
    """一路电解槽的归一化采样。``link_ok=False`` 表示旧值冻结。"""

    slot_id: int
    voltage: float
    timestamp: float
    link_ok: bool = True

    @property
    def status(self) -> str:
        """断连时明确标记，绝不展示虚假稳定数据（§8.4）。"""
        return "live" if self.link_ok else "frozen"


@dataclass(frozen=True)
class Alarm:
    """告警八字段固定子集的 Python 侧表示（§8.4）。"""

    code: str
    level: AlarmLevel
    slot_id: int
    message: str
    timestamp: float
    point: str = ""

    @property
    def is_blocking(self) -> bool:
        """一级 Error 强拦截且必须人工 ack；二三级不阻断。"""
        return self.level == "error"


@dataclass(frozen=True)
class CommandIntent:
    """调控意图——只是建议，未经闸门不得下发（§2.2 铁律 2）。"""

    command_id: str
    slot_id: int
    action: str
    operator: str
    second_operator: str = ""
    plc_interlock_ok: bool = False


@dataclass(frozen=True)
class Confirmation:
    """双人确认记录，写入审计留痕。"""

    intent_id: str
    primary: str
    secondary: str
    timestamp: float
