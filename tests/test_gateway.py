"""采集网关：确定性模拟、批量打包、环形缓冲。"""

from novaos.bus import InMemoryBus
from novaos.gateway import SimulatedAdapter, collect, encode_batch


def test_simulator_is_deterministic() -> None:
    first = SimulatedAdapter(seed=42).read(10)
    second = SimulatedAdapter(seed=42).read(10)
    assert [item.voltage for item in first] == [item.voltage for item in second]
    assert [item.slot_id for item in first] == list(range(1, 11))


def test_simulator_can_mark_link_down() -> None:
    readings = SimulatedAdapter(seed=1, link_ok=False).read(3)
    assert all(item.status == "frozen" for item in readings)


def test_encode_batch_format() -> None:
    readings = SimulatedAdapter(seed=1).read(2)
    payload = encode_batch(readings).decode("utf-8")
    parts = payload.split(";")
    assert len(parts) == 2
    assert parts[0].startswith("1:3.")


def test_collect_publishes_every_tick() -> None:
    bus = InMemoryBus()
    published = collect(SimulatedAdapter(), bus, slot_count=12, ticks=3)
    assert published == 3
    assert bus.depth == 3
