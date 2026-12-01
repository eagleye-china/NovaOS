"""Qt Kiosk 启动器：单窗口、QML 组件级隔离（D7 / §7）。

Qt 依赖惰性导入：未安装 ``kiosk`` extra 时给出明确提示，不影响核心包。
setContextProperty 的 Python 对象保留强引用至 ``app.exec()`` 返回（坑位 77）。
图标与标题栏走 Qt 资源系统（qrc:/nova_kiosk/icons/*），不读磁盘。

坑位 84：Windows 任务栏图标按 exe + AppUserModelID 缓存，须设 AppID 且 load 后 setIcon。
坑位 86：暗色主题下 Windows 原生标题栏仍为浅色，须 DWM immersive dark mode 同步。
"""

from __future__ import annotations

import sys
from pathlib import Path

from novaos import resources_rc  # noqa: F401  # import 即注册 qrc，禁删
from novaos.config import KioskConfig

_APP_ID = "NovaOS.NovaKiosk.P0"
_ICON_ICO = ":/nova_kiosk/icons/nova-kiosk.ico"
_ICON_PNG = ":/nova_kiosk/icons/nova-kiosk-mark.png"
# 20 = Win10 2004+ / Win11；19 = 早期 Win10 1809。
_DWM_DARK_MODE_ATTRS = (20, 19)


def _set_app_id() -> None:
    """Windows 任务栏图标缓存按 AppUserModelID 隔离；非 Windows 静默跳过。"""
    if sys.platform != "win32":
        return
    try:
        import ctypes

        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(_APP_ID)
    except (AttributeError, OSError):
        pass


def set_titlebar_dark(root, is_dark: bool) -> bool:
    """系统标题栏跟随主题（坑位 86）。

    QML 只改客户区；Windows 原生非客户区由 DWM 绘制，须显式切换
    immersive dark mode。非 Windows / 离屏平台无真实 HWND，返回 False。
    """
    if sys.platform != "win32":
        return False
    try:
        import ctypes

        hwnd = ctypes.c_void_p(int(root.winId()))
        value = ctypes.c_int(1 if is_dark else 0)
        dwmapi = ctypes.windll.dwmapi
        for attr in _DWM_DARK_MODE_ATTRS:
            result = dwmapi.DwmSetWindowAttribute(
                hwnd, ctypes.c_uint(attr), ctypes.byref(value), ctypes.sizeof(value)
            )
            if result == 0:
                return True
    except (AttributeError, OSError, TypeError, ValueError):
        pass
    return False


def run_kiosk(config: KioskConfig) -> int:
    """启动单窗口 Kiosk；返回进程退出码。"""
    try:
        from PySide6.QtCore import Property, QObject, Slot
        from PySide6.QtGui import QGuiApplication, QIcon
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

    _set_app_id()
    app = QGuiApplication(sys.argv)
    app.setApplicationName("Nova Kiosk")
    app.setOrganizationName("Nova OS")

    icon = QIcon(_ICON_ICO)
    if icon.isNull():
        icon = QIcon(_ICON_PNG)
    app.setWindowIcon(icon)

    engine = QQmlApplicationEngine()
    try:
        from pyside_nova import init_nova
    except ImportError:
        init_nova = None  # type: ignore[assignment]
    if init_nova is not None:
        init_nova(engine)  # 冻结面 1.14.0：单引擎注册，禁止无参调用

    bridge = KioskBridge(config)  # 强引用，活到 exec() 结束
    engine.rootContext().setContextProperty("kiosk", bridge)
    qml_path = Path(__file__).parent / "qml" / "main.qml"
    engine.load(str(qml_path))
    if not engine.rootObjects():
        print(f"QML 加载失败：{qml_path}", file=sys.stderr)
        return 1

    root = engine.rootObjects()[0]
    try:  # noqa: SIM105 - root 未必是 QQuickWindow（离屏 / 版本差异），防御性兼容
        root.setIcon(icon)
    except (AttributeError, TypeError):
        pass
    set_titlebar_dark(root, True)  # 启动即暗色：系统标题栏同步
    return app.exec()
