# NovaOS 项目接续入口（PROMPT.md · 自包含）

> 位置：`D:/Porjects/PyCharm/PySide6/Nova/NovaOS/PROMPT.md`（本项目第五仓，独立于原四仓）。
> 性质：本项目唯一现行入口；新会话读到本文件即就位。磁盘即事实源。
> **现行锚点 2026-12-01 10:29（T56 · P0 软件落地 + 包名定案）**：CSA 用 `nova-forge scaffold` 建仓后明示精读封版方案并落地，以便 GitHub / PyPI。已按 §A.2 追加 **T56** 并当轮完现。

## 1. 身份与边界
- GitHub 仓库 **`NovaOS`**；PyPI 分发名 **`nova-kiosk`**；Python import 名 **`novaos`**；CLI `nova-kiosk`（`python -m novaos` 等价）。
- **PyPI `novaos` 已被他人占用**（0.1.0 / 2026-03-03），原 scaffold 配置无法发版；CSA 10:29 明示定名 `nova-kiosk`（已核实未占用）。
- CSA=方向/标准/验收/发布（commit/push/tag/PyPI/镜像签名/客户交付）；小诺=实现/自检/验收/文档/账本，**不代发布**。

## 2. 不可单方修订条款（来自封版方案）
- 三条安全铁律：自治（下位机零改动）· 建议不执行（双人确认 + 下位机联锁）· 降级（物理急停独立）。
- 一期锁死：单窗口 EGLFS Kiosk（`StackView` 页内导航）· 单硬件线 x86 · ZeroMQ ipc 数据面 · `asyncua` 替代 `QtOpcUa`。
- 不做：AI 直控 / 三维温度场 / 语音 / 多窗口桌面 / 任何下位机改动。
- Qt 合规：一期 LGPL 路径；商业许可只向 Qt Company 采购；对外文案禁越权表述。
- 工时配额：变现 ≤30% / Nova OS ≤15%。

## 3. 现行实现（T56 · P0 软件可交付部分）
- 冻结面真实 URI：`Nova.Controls` / `Nova.Services` / `Nova.Composite.LayoutShell`；`NovaKioskShell` 只是文档称谓，禁臆造类型。
- 核心零强制依赖；extras `kiosk` / `gateway` / `all`。
- 模块：`constants` / `config` / `models` / `safety`（闸门 + 断连冻结）/ `bus`（内存 + ZeroMQ 惰性）/ `gateway`（模拟 / Modbus / OPC UA / 环形缓冲）/ `alarm`（三级 + 防抖 + 人工 ack）/ `audit`（SQLite WAL）/ `cli`（四入口）/ `app`（Qt 惰性启动）/ `qml/main.qml`（单窗口三角色）。
- 唯一现行方案：`docs/NovaOS-企业级旗舰封版方案-合并可落地-v2.0.0.md`（18 章 / C1–C10 / D1–D9 / R1–R10 / 12 Checklist）；两份 v1.0.0 为史料、逐字不回改。

## 4. 门禁口径（静态 + 子集，禁单列漂亮数字）
- 实跑：`ruff check src tests` 全净 · `pytest tests -q` **39 passed** · `build --no-isolation` sdist+wheel 成功 · `twine check` 双 PASSED · wheel 隔离安装导入与 `--check` 通过 · `qmllint` **EXIT=0 / 0 error**（3 项 context property 警告如实登记）· CLI `--check` 四组全绿 · `--simulate` 5 批 / 2500 样本 / 500 全冻结。
- 坑位 49（Qt 6.12 Windows offscreen 概率性堆损坏）口径沿用工作区总账：不称根治、不把 `EXIT=1` 说成全绿。
- P1 镜像可复现、P2 30 天试点、P3 批量复制需硬件与厂方签字，**不宣称完成**。

## 5. 发布
- 发布前置：`HOW_TO_PUBLISH.md`（PyPI pending publisher 绑定 `novaos-kiosk`/`eagleye-china`/`NovaOS`/`publish.yml`/`pypi`）+ 自检命令。
- 工作流：`.github/workflows/publish.yml`（tag `v*` 触发、`contents: read` + `id-token: write`、`twine check` 后 OIDC 发布）。
- **本轮零 commit / push / tag / PyPI**；全部产物留 CSA 处置。

## 6. 账本
- `CHANGELOG.md`（0.1.0 T56）· 本文件 · 根 `PROMPT.md` · `NOVA_WORKSPACE.md §0` · `.workbuddy/memory/MEMORY.md §4` · `.workbuddy/memory/2026-12-01.md`（六处）。
- 明细：`project_structure.txt` / `THIRD_PARTY_NOTICES.md` / 双语 README / 封版方案 §17 法源链。
- **编号 T56 已销号；待办池 0 项 · 下一个 T57 须 CSA 明示。**
