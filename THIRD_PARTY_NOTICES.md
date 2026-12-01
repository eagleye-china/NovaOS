# 第三方声明与 Qt 合规路径

> 随设备 / 随发行包提供。本文件只陈述许可事实与路径，不构成法律意见、EULA 或双许可承诺。

## 1. 本包

- `nova-kiosk` 自有代码：MIT License，见 `LICENSE`。
- `resources/icons/` 品牌徽标与应用图标：本项目原创 SVG（`nova-kiosk-logo.svg` / `nova-kiosk-mark.svg`），PNG / ICO 为其派生；未使用第三方图库素材或字体文件。

## 2. 运行时依赖

| 组件 | 引入方式 | 许可 | 说明 |
| :--- | :--- | :--- | :--- |
| Python | 运行环境 | PSF License | `>=3.10` |
| PySide6 | `kiosk` extra | LGPLv3 / 商业双许可 | Qt 库本体由 Qt Company 提供；本包不修改 Qt 本体 |
| pyside-nova | `kiosk` extra | 见其仓库 `LICENSE` | QML 组件库；P0 UI 使用的冻结面为 1.14.0 |
| pyzmq | `gateway` extra | BSD-3-Clause | ZeroMQ Python 绑定，见上游发行元数据 |
| pymodbus | `gateway` extra | MIT | Modbus TCP / RTU 采集，见上游发行元数据 |
| asyncua | `gateway` extra | MIT | OPC UA 采集（替代 `QtOpcUa`），见上游发行元数据 |

核心包 `dependencies = []`：以上组件均为可选，按需安装，未安装时对应功能给出明确缺失提示而非静默降级。

## 3. Qt 合规路径（一期 / 小批量）

按封版方案 §11：

1. 提供 Qt 库的**替换手段**——目标平台 `.so` object files 与重链接说明，或允许自行重刷 Qt 库的离线验签通道。
2. 随附 LGPL 声明与源码获取途径；`THIRD_PARTY_NOTICES.md` 每台设备 100% 随附。
3. 不修改 Qt 本体。
4. 每个客户报价单单列「Qt 合规路径」一行。

**批量商业化出货**：Qt 设备开发许可须向 **Qt Company** 采购（按台计费）。本包及项目文档**不得**出现「Nova OS 包含 Qt 商业许可」或类似越权表述。

## 4. 许可核查纪律

任何新 Qt 模块引入前须过许可核查。一期已规避：

- `QtOpcUa` —— 部分后端需商业许可，统一改用 Python `asyncua`；
- `QtWebEngine` / `Qt3D` —— 镜像瘦身同时避开许可面，三维温度场降级为 2.5D 热力图。

## 5. 边界

本文件不预设律师、不起草 EULA、不搞双许可。法律文本不是本项目的交付物；合规责任由设备出货方按上述路径自行履行。
