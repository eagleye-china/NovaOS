"""静态门禁：包名、禁用模块、冻结面 URI、资源与主题口径、史料一致性。"""

from pathlib import Path

ROOT = Path(__file__).parent.parent
QML = ROOT / "src" / "novaos" / "qml" / "main.qml"
APP = ROOT / "src" / "novaos" / "app.py"
ICONS = ROOT / "resources" / "icons"
QRC = ROOT / "resources" / "resources_rc.qrc"
QRC_PY = ROOT / "src" / "novaos" / "resources_rc.py"


def test_distribution_name_is_nova_kiosk() -> None:
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert 'name = "nova-kiosk"' in pyproject
    assert "novaos-kiosk" not in pyproject


def test_version_matches_fallback_constant() -> None:
    import re

    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    constants = (ROOT / "src" / "novaos" / "constants.py").read_text(encoding="utf-8")
    version = re.search(r'^version = "([^"]+)"', pyproject, re.MULTILINE)
    fallback = re.search(r'^FALLBACK_VERSION = "([^"]+)"', constants, re.MULTILINE)
    assert version is not None and fallback is not None
    assert version.group(1) == fallback.group(1)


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


def test_svg_sources_and_derived_icons_present() -> None:
    for name in (
        "nova-kiosk-logo.svg",
        "nova-kiosk-mark.svg",
        "nova-kiosk-logo.png",
        "nova-kiosk-mark.png",
        "nova-kiosk.ico",
        "make_icons.py",
    ):
        assert (ICONS / name).is_file(), name


def test_qrc_lists_all_icon_assets() -> None:
    text = QRC.read_text(encoding="utf-8")
    assert 'prefix="/nova_kiosk"' in text
    for name in (
        "nova-kiosk-logo.svg",
        "nova-kiosk-logo.png",
        "nova-kiosk-mark.svg",
        "nova-kiosk-mark.png",
        "nova-kiosk.ico",
    ):
        assert name in text, name


def test_qrc_compiled_module_present() -> None:
    assert QRC_PY.is_file()
    assert "qInitResources" in QRC_PY.read_text(encoding="utf-8")


def test_qml_uses_qrc_logo_and_mark() -> None:
    text = QML.read_text(encoding="utf-8")
    assert "qrc:/nova_kiosk/icons/nova-kiosk-logo.png" in text
    assert "qrc:/nova_kiosk/icons/nova-kiosk-mark.png" in text
    assert 'objectName: "novaKioskBrand"' in text


def test_dark_theme_by_default() -> None:
    qml = QML.read_text(encoding="utf-8")
    assert "NovaTheme.setDark(true)" in qml
    assert "color: NovaTheme.page" in qml


def test_titlebar_dark_and_app_icon_wired() -> None:
    text = APP.read_text(encoding="utf-8")
    assert "set_titlebar_dark" in text
    assert "DwmSetWindowAttribute" in text
    assert "DWMWA_USE_IMMERSIVE_DARK_MODE" in text or "_DWM_DARK_MODE_ATTRS" in text
    assert ":/nova_kiosk/icons/nova-kiosk.ico" in text
    assert "SetCurrentProcessExplicitAppUserModelID" in text
    assert "init_nova(engine)" in text


def test_readmes_embed_logo_absolute_url() -> None:
    url = "https://raw.githubusercontent.com/eagleye-china/NovaOS/main/resources/icons/nova-kiosk-logo.png"
    for name in ("README.md", "README_zh.md"):
        assert url in (ROOT / name).read_text(encoding="utf-8"), name
