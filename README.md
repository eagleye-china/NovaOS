<div align="center">

<img src="https://raw.githubusercontent.com/eagleye-china/NovaOS/main/resources/icons/nova-kiosk-logo.png" alt="Nova Kiosk" width="520">

# Nova OS · Industrial Kiosk Runtime

**A Qt Quick Kiosk runtime and data-plane gateway for industrial HMI — upper machine only, lower machine untouched.**

[![PyPI version](https://img.shields.io/pypi/v/nova-kiosk?color=blue&label=PyPI)](https://pypi.org/project/nova-kiosk/)
[![Python Version](https://img.shields.io/pypi/pyversions/nova-kiosk)](https://pypi.org/project/nova-kiosk/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Code style: ruff](https://img.shields.io/badge/code%20style-ruff-4B8BBE)](https://github.com/astral-sh/ruff)

[English](README.md) · [简体中文](README_zh.md)

</div>

> **P0 prototype.** Not a full OS image, not a closed-loop controller. The lower machine (PLC / slot controller) is never modified.

---

## At a glance

| Layer | What ships in 0.1.x | What it deliberately avoids |
| --- | --- | --- |
| HMI | One full-screen Qt Quick window; three role workbenches by in-page navigation | A second `Window`, multi-window desktop, voice or 3D temperature fields |
| Data plane | Collector process reads Modbus TCP / OPC UA / custom TCP, publishes normalized samples over ZeroMQ `ipc://` | Protocol parsing on the QML thread |
| Safety | Machine-checkable gate: source whitelist, dual confirmation, lower-machine interlock, freeze on disconnect | AI direct control of any actuator |
| Audit | SQLite WAL trail of every instruction, including both confirmations | Silent or mutable in-memory logs |
| Packaging | Zero mandatory core dependencies; `kiosk` / `gateway` / `all` extras; qrc-embedded brand assets | Bundled Qt commercial licence |

Distribution name is **`nova-kiosk`** (`novaos` on PyPI belongs to another project); the import name remains `novaos`. GitHub repository: `NovaOS`.

## What this is

Nova OS replaces only the **upper machine** — the human-machine interface. It provides:

- **Single-window Kiosk UI** — full-screen `ApplicationWindow`, dark theme by default, qrc-backed logo and application icon. Three roles (director / engineer / operator) switch inside the same window, per EGLFS hard constraint.
- **Data-plane gateway** — a separate collector process reading Modbus TCP / OPC UA / custom TCP, publishing normalized samples over ZeroMQ `ipc://`. The QML thread never parses a protocol.
- **Safety gate** — machine-checkable enforcement of the three rules below. `auto_control=True` is rejected at startup.
- **Audit trail** — SQLite WAL log of every instruction, including dual confirmation.
- **Offline simulation** — full P0 data flow without hardware or third-party protocol packages.

## Three safety rules (non-negotiable)

1. **Autonomy** — if the upper machine dies, disconnects or reboots, the lower machine keeps running unchanged. This is test 0 of every acceptance run.
2. **Suggest, never execute** — an instruction is released only after operator confirmation **and** lower-machine interlock validation. There is no AI closed-loop control.
3. **Degrade safely** — a physical E-stop / hard manual panel stays independent of Nova OS.

Explicitly out of scope for phase one: AI direct control, real-time 3D temperature fields, voice interaction, multi-window desktops, and any change to the lower machine.

## Install

```bash
pip install nova-kiosk                 # core: zero mandatory dependencies
pip install "nova-kiosk[all]"          # + Qt UI, pyside-nova, ZeroMQ, protocol adapters
```

`pyside-nova` on PyPI is an older release; the frozen 1.14.0 API used by this repository's QML requires a source install. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Quick start

```bash
nova-kiosk --version
nova-kiosk --check                     # static gate: config + forbidden-component scan
nova-kiosk --simulate --slots 500 --ticks 5   # P0 data flow, no hardware needed
nova-kiosk --kiosk                     # launch the single-window UI (needs [kiosk] extra)
```

```python
from novaos import __version__
from novaos.config import KioskConfig
from novaos.safety import assert_command_allowed

print(__version__, KioskConfig().slot_count)
```

`--simulate` writes nothing outside a temporary directory. `--kiosk` needs a Qt platform; on headless Linux use `QT_QPA_PLATFORM=offscreen`.

## Acceptance boundary

This package covers the **software-deliverable part of P0**: static gate, simulated data flow, safety enforcement, audit, and a Kiosk UI skeleton. Image reproducibility (P1), 30-day plant trials (P2) and volume production (P3) require hardware, plant sign-off and CSA release — they are not claimed here. Performance numbers come from reports, not adjectives.

## Qt compliance

PySide6 is LGPLv3. Phase-one pilots use the LGPL path with replacement means and notices supplied with each device. Commercial Qt licences are purchased only from Qt Company; this project never claims to include one. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

Releases (commit / push / tag / PyPI / image signing / customer delivery) are performed by the project author only.

---

<p align="center"><sub>If this project helps you, you can <a href="https://ifdian.net/a/eagleye168600">buy me a coffee</a> — entirely optional, no strings attached.</sub></p>
