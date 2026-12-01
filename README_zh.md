<div align="center">

<img src="https://raw.githubusercontent.com/eagleye-china/NovaOS/main/resources/icons/nova-kiosk-logo.png" alt="Nova Kiosk" width="520">

# Nova OS · 工业 Kiosk 运行时

**面向工业 HMI 的 Qt Quick Kiosk 运行时与数据面网关 —— 只替换上位机，下位机零改动。**

[![PyPI version](https://img.shields.io/pypi/v/nova-kiosk?color=blue&label=PyPI)](https://pypi.org/project/nova-kiosk/)
[![Python Version](https://img.shields.io/pypi/pyversions/nova-kiosk)](https://pypi.org/project/nova-kiosk/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Code style: ruff](https://img.shields.io/badge/code%20style-ruff-4B8BBE)](https://github.com/astral-sh/ruff)

[English](README.md) · [简体中文](README_zh.md)

</div>

> **P0 原型。** 不是完整 OS 镜像，不是闭环控制器。下位机（槽控机 / PLC）零改动。

---

## 一览

| 层 | 0.1.x 交付 | 刻意不做 |
| --- | --- | --- |
| HMI | 单个全屏 Qt Quick 窗口，默认暗色主题；徽标与应用图标走 qrc 内嵌资源；三角色页内切换 | 第二个 `Window`、多窗口桌面、语音、三维温度场 |
| 数据面 | 独立采集进程读取 Modbus TCP / OPC UA / 自定义 TCP，经 ZeroMQ `ipc://` 发布归一化数据 | QML 主线程解析协议 |
| 安全 | 可机检闸门：来源白名单、双人确认、下位机联锁、断连冻结 | AI 直控任何执行机构 |
| 审计 | SQLite WAL 记录每条指令，含双确认 | 静默或可篡改的内存日志 |
| 打包 | 核心零强制依赖；`kiosk` / `gateway` / `all` 三种 extras；品牌资源内嵌 | 捆绑 Qt 商业授权 |

分发名为 **`nova-kiosk`**（PyPI 上的 `novaos` 属于另一个项目），import 包名仍为 `novaos`。GitHub 仓库：`NovaOS`。

## 这是什么

Nova OS 只替换**上位机**——人机界面层。本包提供：

- **单窗口 Kiosk 界面**：全屏 `ApplicationWindow`，默认暗色主题，徽标与应用图标由 qrc 资源系统承载；值班长 / 工程师 / 操作员三角色在同一窗口内切换（EGLFS 硬约束）。
- **数据面网关**：独立采集进程读取 Modbus TCP / OPC UA / 自定义 TCP，经 ZeroMQ `ipc://` 发布归一化数据；QML 主线程零协议解析。
- **安全闸门**：三条安全铁律的可机检实现；`auto_control=True` 启动即拒绝。
- **审计留痕**：SQLite WAL 记录每条指令，含双人确认。
- **离线模拟**：无需硬件与第三方协议包即可跑通 P0 数据流。

## 三条安全铁律（不可单方修订）

1. **自治**：上位机掉线 / 死机 / 重启时，下位机按既有逻辑继续运转——一切验收的第 0 项测试。
2. **建议不执行**：任何调控指令须经「操作员界面确认 + 下位机侧联锁校验」双层把关后才下发；无 AI 直控。
3. **降级**：外置物理急停 / 硬手操面板独立于 Nova OS 供电与运行。

一期明确不做：AI 直控、实时三维温度场、语音交互、多窗口桌面，以及任何对下位机的改动。

## 安装

```bash
pip install nova-kiosk                 # 核心零强制依赖
pip install "nova-kiosk[all]"          # + Qt 界面、pyside-nova、ZeroMQ、协议适配器
```

PyPI 上的 `pyside-nova` 是较旧版本；本仓 QML 使用的冻结面 1.14.0 需源码安装，详见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

## 快速开始

```bash
nova-kiosk --version
nova-kiosk --check                     # 静态门禁：配置校验 + 禁用组件扫描
nova-kiosk --simulate --slots 500 --ticks 5   # P0 数据流，无需硬件
nova-kiosk --kiosk                     # 启动单窗口界面（需 [kiosk] extra）
```

```python
from novaos import __version__
from novaos.config import KioskConfig
from novaos.safety import assert_command_allowed

print(__version__, KioskConfig().slot_count)
```

`--simulate` 只在临时目录写文件。`--kiosk` 需要 Qt 平台；无头 Linux 用 `QT_QPA_PLATFORM=offscreen`。

## 验收边界

本包覆盖 **P0 的软件可交付部分**：静态门禁、模拟数据流、安全强制、审计与 Kiosk 界面骨架。镜像可复现（P1）、30 天现场试点（P2）、批量复制（P3）需要硬件、厂方签字与 CSA 发布，此处不作宣称。性能数字以压测报告为准，不写营销形容词。

## Qt 合规

PySide6 为 LGPLv3。一期试点走 LGPL 合规路径，随设备提供替换手段与声明。Qt 商业许可只向 Qt Company 采购，本包**不包含**任何 Qt 商业授权。详见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

对外发布（commit / push / tag / PyPI / 镜像签名 / 客户交付）一律由项目作者执行。

---

<p align="center"><sub>如果这个项目帮到你，欢迎 <a href="https://ifdian.net/a/eagleye168600">请我喝杯咖啡</a> —— 完全自愿，不设任何回报。</sub></p>
