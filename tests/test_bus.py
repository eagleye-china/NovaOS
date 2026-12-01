"""零依赖内存总线：发布/订阅顺序与深度。"""

from novaos.bus import InMemoryBus


def test_fifo_and_depth() -> None:
    bus = InMemoryBus()
    assert bus.depth == 0
    bus.publish(b"a")
    bus.publish(b"b")
    assert bus.depth == 2
    assert list(bus.subscribe()) == [b"a", b"b"]
    assert bus.depth == 0
