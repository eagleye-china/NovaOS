"""静态门禁：包名、禁用模块、冻结面 URI、史料一致性。"""

from pathlib import Path

ROOT = Path(__file__).parent.parent
QML = ROOT / "src" / "novaos" / "qml" / "main.qml"


def test_distribution_name_is_nova_kiosk() -> None:
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert 'name = "nova-kiosk"' in pyproject
    assert "novaos-kiosk" not in pyproject


def test_forbidden_qt_modules_absent_from_qml() -> None:
    text = QML.read_text(encoding="utf-8")
    for module in ("QtOpcUa", "QtWebEngine", "Qt3D"):
        assert module not in text


def test_frozen_uri_only() -> None:
    text = QML.read_text(encoding="utf-8")
    allowed = {"Nova.Controls", "Nova.Services", "Nova.Composite.LayoutShell"}
    imports = {line.split()[1] for line in text.splitlines() if line.startswith("import Nova.")}
    assert imports
    assert imports <= allowed


def test_no_imagined_kiosk_shell_type() -> None:
    code_lines = [
        line
        for line in QML.read_text(encoding="utf-8").splitlines()
        if not line.lstrip().startswith("//")
    ]
    assert "NovaKioskShell" not in "\n".join(code_lines)


def test_core_has_no_mandatory_dependencies() -> None:
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert "dependencies = []" in pyproject
