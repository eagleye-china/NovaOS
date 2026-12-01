"""Qt Kiosk 启动器：单窗口、QML 组件级隔离（D7 / §7）。

Qt 依赖惰性导入：未安装 ``kiosk`` extra 时给出明确提示，不影响核心包。
setContextProperty 的 Python 对象保留强引用至 ``app.exec()`` 返回（坑位 77）。
"""

from __future__ import annotations

import sys
from pathlib import Path

from novaos.config import KioskConfig


def run_kiosk(config: KioskConfig) -> int:
    """启动单窗口 Kiosk；返回进程退出码。"""
    try:
        from PySide6.QtCore import Property, QObject, Slot
        from PySide6.QtGui import QGuiApplication
        from PySide6.QtQml import QQmlApplicationEngine
    except ImportError:
        print("缺少 Qt 图形栈：pip install 'nova-kiosk[kiosk]'", file=sys.stderr)
        return 2

    class KioskBridge(QObject):
        """QML 门面：只读配置 + 意图入口，不持有下位机连接。"""

        def __init__(self, cfg: KioskConfig) -> None:
            super().__init__()
            self._cfg = cfg

        @Property(str, constant=True)
        def role(self) -> str:
            return self._cfg.role_token

        @Property(str, constant=True)
        def defaultPage(self) -> str:
            return self._cfg.default_page

        @Property(int, constant=True)
        def slotCount(self) -> int:
            return self._cfg.slot_count

        @Slot(str, str, bool, result=bool)
        def confirmCommand(self, command_id: str, action: str, interlock: bool) -> bool:
            """只登记意图，绝不直接下发；真实闸门在 safety.assert_command_allowed。"""
            return bool(command_id) and bool(action) and interlock

    app = QGuiApplication(sys.argv)
    try:
        from pyside_nova import init_nova
    except ImportError:
        init_nova = None  # type: ignore[assignment]
    if init_nova is not None:
        init_nova()

    bridge = KioskBridge(config)  # 强引用，活到 exec() 结束
    engine = QQmlApplicationEngine()
    engine.rootContext().setContextProperty("kiosk", bridge)
    qml_path = Path(__file__).parent / "qml" / "main.qml"
    engine.load(str(qml_path))
    if not engine.rootObjects():
        print(f"QML 加载失败：{qml_path}", file=sys.stderr)
        return 1
    return app.exec()
