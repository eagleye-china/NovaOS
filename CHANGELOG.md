# Changelog

所有版本变更遵循 [Semantic Versioning](https://semver.org/)。

## [0.1.0] - 2026-12-01 · T56 NovaOS P0 软件落地

### 阻塞项校准
- **PyPI `novaos` 已被他人占用**（0.1.0 / 2026-03-03），原 scaffold 配置无法发版 → CSA 10:29 明示定名 **`nova-kiosk`**（已核实 PyPI 未占用）；GitHub 仓库仍 `NovaOS`，import 包名仍 `novaos`，CLI 入口 `nova-kiosk`。

### Features
- 核心零强制依赖；`kiosk` / `gateway` / `all` 三组 extras，未装可选依赖时给明确缺失提示。
- `safety.py`：三条安全铁律机检——建议不执行（双人确认 + 下位机联锁）、断连冻结旧值并标记、禁自动下发；禁用 AI 直控配置校验。
- `bus.py` / `gateway.py`：ZeroMQ `ipc://` 数据面可选栈、`InMemoryBus` 零依赖降级、采集网关 500 槽环形缓冲 + 批量打包、Modbus / OPC UA 插件惰性导入（`asyncua` 替代 `QtOpcUa`）。
- `alarm.py`：三级告警 + 同点位防抖 + 人工 ack（告警不自动消失）+ 断连告警。
- `audit.py`：SQLite WAL 审计留痕，记录账号 / 时间 / 原值 / 新值 / 备注 / 第二确认人。
- `cli.py`：`--version` / `--check` / `--simulate` / `--kiosk` 四个入口。
- `qml/main.qml`：单窗口 `ApplicationWindow` + `StackView` 三角色页内导航；冻结面真实 URI `Nova.Controls` / `Nova.Services` / `Nova.Composite.LayoutShell`（`NovaKioskShell` 仅为文档称谓，不臆造类型）；无 `QtOpcUa` / `QtWebEngine` / `Qt3D`。

### Docs & release
- 双语 README 重写为真实定位与验收边界；新增 `THIRD_PARTY_NOTICES.md`（LGPL 路径 / 不越权 Qt 授权表述）。
- `publish.yml` 补 `contents: read` + `twine check`；`HOW_TO_PUBLISH.md` 校准包名与前置自检。

### 边界
- 覆盖 P0 软件可交付部分；P1 镜像可复现、P2 现场试点、P3 批量复制需硬件与厂方签字，**不宣称完成**。
- 本轮零 commit / push / tag / PyPI，发布归 CSA。
