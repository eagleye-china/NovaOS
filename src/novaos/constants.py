"""Nova OS 常量：冻结面 URI、安全口径、发布标识。

事实源：``docs/NovaOS-企业级旗舰封版方案-合并可落地-v2.0.0.md``
与 ``pyside-nova/api/nova-api-1.14.0.json``（155 类型 / 指纹 35c0bf7d49e5929a）。
"""

DISTRIBUTION_NAME = "nova-kiosk"
FALLBACK_VERSION = "0.1.1"

# 冻结面真实模块 URI。NovaKioskShell 只是文档称谓，不作为类型引用。
QML_MODULES: tuple[str, ...] = (
    "Nova.Controls",
    "Nova.Services",
    "Nova.Composite.LayoutShell",
)

# 一期禁引入的 Qt 模块（合规 §11 / ADR D9）。
FORBIDDEN_QT_MODULES: tuple[str, ...] = (
    "QtOpcUa",
    "QtWebEngine",
    "Qt3D",
)

# 告警三级（§8.4）。
ALARM_LEVELS: tuple[str, ...] = ("error", "warning", "notice")

# 三角色工作台（§8.2）：文档称谓 -> 页内导航 key。
ROLE_PAGES: dict[str, str] = {
    "director": "overview",
    "engineer": "analysis",
    "operator": "touch",
}

# 安全铁律 2：指令来源白名单。除操作员界面确认外一律拒绝。
ALLOWED_COMMAND_SOURCES: tuple[str, ...] = ("operator_confirmed",)

# 高危操作双人确认（§8.2）与断连保护（§8.4）的机器可读标记。
DUAL_CONFIRM_REQUIRED = True
FREEZE_ON_DISCONNECT = True
