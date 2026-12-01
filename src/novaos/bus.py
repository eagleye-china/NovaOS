"""数据面总线：ZeroMQ ``ipc://`` 可选栈 + 零依赖内存总线（ADR D8）。

UI 进程只订阅归一化数据、只渲染、只 emit 意图；协议解析全在采集进程。
未安装 ``pyzmq`` 时 ``IpcBus`` 给出明确提示，不静默降级为假数据。
"""

from __future__ import annotations

from collections.abc import Iterator


class MessageBus:
    """发布/订阅接口。Payload 为 UTF-8 编码的紧凑文本或 JSON。"""

    def publish(self, payload: bytes) -> None:
        raise NotImplementedError

    def subscribe(self) -> Iterator[bytes]:
        raise NotImplementedError
        yield b""  # pragma: no cover - 使方法成为生成器契约


class InMemoryBus(MessageBus):
    """零依赖总线：P0 模拟、单元测试与无协议包环境使用。"""

    def __init__(self) -> None:
        self._queue: list[bytes] = []

    def publish(self, payload: bytes) -> None:
        self._queue.append(payload)

    def subscribe(self) -> Iterator[bytes]:
        while self._queue:
            yield self._queue.pop(0)

    @property
    def depth(self) -> int:
        return len(self._queue)


class IpcBus(MessageBus):
    """ZeroMQ PUB/SUB 本地套接字封装；仅 ``gateway`` extra 提供依赖。"""

    def __init__(self, endpoint: str, *, role: str) -> None:
        if role not in ("pub", "sub"):
            msg = f"IpcBus 角色只能是 pub / sub，收到 {role!r}"
            raise ValueError(msg)
        self._endpoint = endpoint
        self._role = role
        self._zmq = self._load_zmq()
        self._context = self._zmq.Context.instance()
        self._socket = self._context.socket(
            self._zmq.PUB if role == "pub" else self._zmq.SUB,
        )
        if role == "pub":
            self._socket.bind(endpoint)
        else:
            self._socket.connect(endpoint)
            self._socket.setsockopt_string(self._zmq.SUBSCRIBE, "")

    @staticmethod
    def _load_zmq():  # type: ignore[no-untyped-def]
        try:
            import zmq
        except ImportError as exc:
            msg = "缺少 ZeroMQ 依赖：pip install 'nova-kiosk[gateway]'"
            raise RuntimeError(msg) from exc
        return zmq

    def publish(self, payload: bytes) -> None:
        if self._role != "pub":
            msg = "sub 角色不能发布"
            raise RuntimeError(msg)
        self._socket.send(payload)

    def subscribe(self) -> Iterator[bytes]:
        if self._role != "sub":
            msg = "pub 角色不能订阅"
            raise RuntimeError(msg)
        while True:
            yield self._socket.recv()

    def close(self) -> None:
        self._socket.close(linger=0)
