"""采集网关：协议插件、环形缓冲、50ms 批量打包（§6.2 / ADR D8）。

采集运行在独立进程；QML 主线程零协议解析。工业协议依赖惰性导入，
未安装时只在真正实例化对应适配器时报错，不影响核心包安装与纯逻辑测试。
"""

from __future__ import annotations

import random
import time
from collections import deque
from typing import Protocol

from novaos.bus import MessageBus
from novaos.models import SlotReading


class ProtocolAdapter(Protocol):
    """协议适配器契约：一次读取返回一批归一化槽位样本。"""

    def read(self, slot_count: int) -> list[SlotReading]:
        ...


class SimulatedAdapter:
    """确定性 P0 模拟器：500 槽 × 100ms，无硬件、无第三方依赖。"""

    def __init__(self, *, seed: int = 20261201, link_ok: bool = True) -> None:
        self._rng = random.Random(seed)
        self._link_ok = link_ok

    def read(self, slot_count: int) -> list[SlotReading]:
        now = time.time()
        return [
            SlotReading(
                slot_id=index + 1,
                voltage=round(3.9 + self._rng.random() * 0.2, 4),
                timestamp=now,
                link_ok=self._link_ok,
            )
            for index in range(slot_count)
        ]


class ModbusAdapter:
    """Modbus TCP 采集；``pymodbus`` 惰性导入。"""

    def __init__(self, host: str, *, port: int = 502, unit_id: int = 1) -> None:
        self.host = host
        self.port = port
        self.unit_id = unit_id

    def read(self, slot_count: int) -> list[SlotReading]:
        try:
            from pymodbus.client import ModbusTcpClient
        except ImportError as exc:
            msg = "缺少 Modbus 依赖：pip install 'nova-kiosk[gateway]'"
            raise RuntimeError(msg) from exc
        now = time.time()
        client = ModbusTcpClient(self.host, port=self.port)
        try:
            response = client.read_holding_registers(0, slot_count, slave=self.unit_id)
            if response.isError():
                return [SlotReading(i + 1, 0.0, now, False) for i in range(slot_count)]
            return [
                SlotReading(
                    slot_id=index + 1,
                    voltage=float(value) / 1000.0,
                    timestamp=now,
                )
                for index, value in enumerate(response.registers)
            ]
        finally:
            client.close()


class OpcUaAdapter:
    """OPC UA 采集；统一 Python ``asyncua``，禁 ``QtOpcUa``（§6.1 / 合规 §11）。"""

    def __init__(self, endpoint_url: str, *, node_id: str) -> None:
        self.endpoint_url = endpoint_url
        self.node_id = node_id

    def read(self, slot_count: int) -> list[SlotReading]:
        try:
            from asyncua import Client
        except ImportError as exc:
            msg = "缺少 OPC UA 依赖：pip install 'nova-kiosk[gateway]'"
            raise RuntimeError(msg) from exc
        now = time.time()
        with Client(url=self.endpoint_url) as client:
            node = client.get_node(self.node_id)
            values = node.get_value()
        series = list(values)[:slot_count]
        return [
            SlotReading(
                slot_id=index + 1,
                voltage=float(value),
                timestamp=now,
            )
            for index, value in enumerate(series)
        ]


def encode_batch(readings: list[SlotReading]) -> bytes:
    """紧凑编码：``slot_id:voltage:link_ok`` 以 ``;`` 分隔。"""
    body = ";".join(
        f"{item.slot_id}:{item.voltage:.4f}:{int(item.link_ok)}" for item in readings
    )
    return body.encode("utf-8")


def collect(
    adapter: ProtocolAdapter,
    bus: MessageBus,
    *,
    slot_count: int,
    ticks: int,
    buffer_size: int = 2000,
) -> int:
    """运行 ``ticks`` 轮采集并返回发布批次数；环形缓冲防无界增长。"""
    ring: deque[SlotReading] = deque(maxlen=max(slot_count, buffer_size))
    published = 0
    for _ in range(ticks):
        ring.extend(adapter.read(slot_count))
        bus.publish(encode_batch(list(ring)[-slot_count:]))
        published += 1
    return published
