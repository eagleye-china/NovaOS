"""Kiosk 配置：冻结字段 + 启动期校验。"""

from __future__ import annotations

from dataclasses import dataclass

from novaos.constants import ROLE_PAGES


@dataclass(frozen=True)
class KioskConfig:
    """P0 原型配置。所有字段可序列化，便于配方驱动。"""

    role_token: str = "operator"
    ipc_endpoint: str = "ipc:///tmp/nova-kiosk-p0.sock"
    poll_interval_ms: int = 100
    slot_count: int = 500
    alarm_debounce_ms: int = 1000
    audit_db: str = ":memory:"
    auto_control: bool = False
    hot_zone_mm: int = 15

    def __post_init__(self) -> None:
        if self.role_token not in ROLE_PAGES:
            msg = f"未知角色令牌：{self.role_token!r}，允许值={sorted(ROLE_PAGES)}"
            raise ValueError(msg)
        if self.slot_count < 1:
            msg = f"slot_count 必须为正整数，收到 {self.slot_count}"
            raise ValueError(msg)
        if self.poll_interval_ms < 10:
            msg = f"poll_interval_ms 不得小于 10，收到 {self.poll_interval_ms}"
            raise ValueError(msg)
        if self.alarm_debounce_ms < 0:
            msg = f"alarm_debounce_ms 不得为负，收到 {self.alarm_debounce_ms}"
            raise ValueError(msg)
        if self.hot_zone_mm < 15:
            msg = "触控热区不得小于 15mm × 15mm（§8.2）"
            raise ValueError(msg)
        if self.auto_control:
            msg = "AI 直控 / 自动闭环不在一期范围（§2.2 铁律 2 / ADR D9）"
            raise ValueError(msg)

    @property
    def default_page(self) -> str:
        """登录角色令牌决定默认页（§7）。"""
        return ROLE_PAGES[self.role_token]
