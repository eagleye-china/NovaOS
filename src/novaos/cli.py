"""统一 CLI：``--version`` / ``--check`` / ``--simulate`` / ``--kiosk``。"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from novaos import __version__
from novaos.alarm import AlarmModel
from novaos.audit import AuditLog
from novaos.bus import InMemoryBus
from novaos.config import KioskConfig
from novaos.constants import (
    DISTRIBUTION_NAME,
    FORBIDDEN_QT_MODULES,
    QML_MODULES,
)
from novaos.gateway import SimulatedAdapter, collect
from novaos.models import Alarm, CommandIntent
from novaos.safety import SafetyViolationError, assert_command_allowed, freeze_readings


def static_check(config: KioskConfig) -> dict[str, object]:
    """静态门禁：配置、禁用模块、冻结面 URI、安全闸门四组检查。"""
    forbidden_hits: list[str] = []
    qml_dir = Path(__file__).parent / "qml"
    qml_files = sorted(qml_dir.glob("*.qml")) if qml_dir.is_dir() else []
    for path in qml_files:
        text = path.read_text(encoding="utf-8")
        forbidden_hits.extend(
            f"{path.name}:{module}" for module in FORBIDDEN_QT_MODULES if module in text
        )
    imports = sorted(
        {
            line.split()[1]
            for path in qml_files
            for line in path.read_text(encoding="utf-8").splitlines()
            if line.startswith("import ") and len(line.split()) >= 2
        },
    )
    nova_imports = [item for item in imports if item.startswith("Nova.")]
    unknown_imports = [item for item in nova_imports if item not in QML_MODULES]

    rejection = ""
    unsafe = CommandIntent(
        command_id="gate-probe",
        slot_id=1,
        action="probe",
        operator="self-check",
    )
    try:
        assert_command_allowed(unsafe, link_connected=True, source="auto")
    except SafetyViolationError as exc:
        rejection = str(exc)

    return {
        "distribution": DISTRIBUTION_NAME,
        "version": __version__,
        "config_ok": config.role_token in {"director", "engineer", "operator"},
        "qml_files": len(qml_files),
        "forbidden_modules": forbidden_hits,
        "nova_imports": nova_imports,
        "unknown_imports": unknown_imports,
        "safety_gate_rejects_auto": bool(rejection),
        "rejection": rejection,
    }


def simulate(config: KioskConfig, *, slots: int, ticks: int) -> dict[str, object]:
    """P0 数据流模拟：采集 -> 发布 -> 冻结判定 -> 告警 -> 审计。"""
    bus = InMemoryBus()
    adapter = SimulatedAdapter(seed=20261201)
    batches = collect(adapter, bus, slot_count=slots, ticks=ticks)
    frames = list(bus.subscribe())
    samples = sum(frame.count(b";") + 1 for frame in frames)

    frozen = freeze_readings(adapter.read(slots), connected=False)
    all_frozen = all(item.status == "frozen" for item in frozen)

    alarms = AlarmModel(debounce_ms=config.alarm_debounce_ms)
    comm_lost = Alarm(
        code="COMM_LOST",
        level="error",
        slot_id=0,
        message="通信中断：旧数值冻结，禁止自动下发",
        timestamp=0.0,
        point="gateway",
    )
    added = alarms.add(comm_lost)
    suppressed = alarms.add(comm_lost) is False

    intent = CommandIntent(
        command_id="SIM-001",
        slot_id=1,
        action="出铝",
        operator="operator-01",
        second_operator="engineer-02",
        plc_interlock_ok=True,
    )
    with AuditLog(config.audit_db) as audit:
        assert_command_allowed(intent, link_connected=True, source="operator_confirmed")
        audit.record(intent, timestamp=0.0)
        audited = audit.count()

    return {
        "batches": batches,
        "frames": len(frames),
        "samples": samples,
        "frozen_samples": len(frozen),
        "all_frozen": all_frozen,
        "alarm_added": added,
        "alarm_suppressed": suppressed,
        "pending_alarms": len(alarms.pending()),
        "audit_rows": audited,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="nova-kiosk",
        description="Nova OS P0 Kiosk runtime — safety-gated, offline-first.",
    )
    parser.add_argument(
        "-V",
        "--version",
        action="version",
        version=f"nova-kiosk {__version__}",
    )
    parser.add_argument("--role", default="operator", help="角色令牌：director/engineer/operator")
    parser.add_argument("--check", action="store_true", help="运行静态门禁并输出 JSON")
    parser.add_argument("--simulate", action="store_true", help="运行 P0 数据流模拟")
    parser.add_argument("--slots", type=int, default=500, help="模拟槽数")
    parser.add_argument("--ticks", type=int, default=5, help="模拟采集轮数")
    parser.add_argument("--kiosk", action="store_true", help="启动单窗口 Qt 界面")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        config = KioskConfig(role_token=args.role)
    except ValueError as exc:
        print(f"配置错误：{exc}", file=sys.stderr)
        return 2

    did_something = False
    if args.check:
        did_something = True
        result = static_check(config)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        if result["forbidden_modules"] or result["unknown_imports"]:
            return 1
        if not result["safety_gate_rejects_auto"]:
            return 1
    if args.simulate:
        did_something = True
        print(json.dumps(simulate(config, slots=args.slots, ticks=args.ticks), ensure_ascii=False))
    if args.kiosk:
        did_something = True
        from novaos.app import run_kiosk

        return run_kiosk(config)
    if not did_something:
        build_parser().print_help()
    return 0
