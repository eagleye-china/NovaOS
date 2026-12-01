# Changelog

所有版本变更遵循 [Semantic Versioning](https://semver.org/)。

## [0.1.1] - 2026-12-01 · T56 追加：品牌资源 / qrc / 暗色主题

- **PyPI 0.1.0 已由 CSA 发布成功**，本版为重发备料（README 与图片需在 PyPI 重新上传后才能更新）。
- `resources/icons/`：新增 `nova-kiosk-logo.svg`（横排徽标）、`nova-kiosk-mark.svg`（方形应用标记）两份 SVG 法源；由 `make_icons.py` 派生 1280×400 PNG、512×512 PNG 与 16/24/32/48/64/128/256 多尺寸 ICO，派生文件禁手改。
- `resources/resources_rc.qrc` 编译为 `src/novaos/resources_rc.py`；`app.py` import 注册资源，经 `QIcon` 设置应用图标并设 Windows `AppUserModelID`（坑位 84）。
- `qml/main.qml`：`Image` 走 `qrc:/nova_kiosk/icons/*`；启动即 `NovaTheme.setDark(true)`，窗口底色取 `NovaTheme.page`，文本改 `primaryText` / `textColor`；`app.py` 同步 `DwmSetWindowAttribute(DWMWA_USE_IMMERSIVE_DARK_MODE)` 使 Windows 原生标题栏随暗色（坑位 86）。离屏实跑验证背景 `#121216`、qrc 徽标加载成功。
- 修正 `init_nova(engine)` 调用：冻结面 1.14.0 为单引擎签名，原无参调用在真实 `[kiosk]` 环境会抛 `TypeError`。
- 双语 README 按徽标 + 能力一览 + 事实边界重排；徽标用绝对 raw 链接（PyPI 会剥离相对图片路径）。
- 静态门禁新增 qrc / 图标 / 暗色主题断言；ruff、pytest、`qmllint`、`build`、`twine check`、wheel 安装校验全跑。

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
