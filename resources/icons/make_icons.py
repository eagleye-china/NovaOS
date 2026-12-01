"""从 SVG 法源派生 PNG / ICO：唯一法源是同目录的两份 SVG，派生文件禁手改。

用法::

    python resources/icons/make_icons.py

离线运行：优先离屏平台，不依赖显示器；QtSvg 负责矢量渲染，Pillow 负责 ICO 封装。
"""

from __future__ import annotations

import io
import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PIL import Image  # noqa: E402
from PySide6.QtCore import QBuffer, QByteArray, QIODevice, QSize  # noqa: E402
from PySide6.QtGui import QColor, QGuiApplication, QImage, QPainter  # noqa: E402
from PySide6.QtSvg import QSvgRenderer  # noqa: E402

HERE = Path(__file__).resolve().parent
LIGHT_SVG = HERE / "nova-kiosk-logo.svg"
MARK_SVG = HERE / "nova-kiosk-mark.svg"
ICON_SIZES = (16, 24, 32, 48, 64, 128, 256)


def render(svg: Path, width: int, height: int) -> Image.Image:
    """把 SVG 渲染为指定像素尺寸的 RGBA 位图。"""
    renderer = QSvgRenderer(str(svg))
    if not renderer.isValid():
        msg = f"SVG 无法解析：{svg}"
        raise RuntimeError(msg)
    image = QImage(QSize(width, height), QImage.Format.Format_ARGB32_Premultiplied)
    image.fill(QColor(0, 0, 0, 0))
    painter = QPainter(image)
    renderer.render(painter)
    painter.end()
    data = QByteArray()
    buffer = QBuffer(data)
    buffer.open(QIODevice.OpenModeFlag.WriteOnly)
    if not image.save(buffer, "PNG"):
        msg = f"PNG 渲染失败：{svg}"
        raise RuntimeError(msg)
    buffer.close()
    with Image.open(io.BytesIO(bytes(data))) as bitmap:
        return bitmap.convert("RGBA")


def main() -> int:
    """派生 README 徽标、应用 PNG 与多尺寸 ICO。"""
    app = QGuiApplication([])  # noqa: F841 - 保持 QSvg 字体渲染上下文存活
    light = render(LIGHT_SVG, 1280, 400)
    light.save(HERE / "nova-kiosk-logo.png")

    mark = render(MARK_SVG, 512, 512)
    mark.save(HERE / "nova-kiosk-mark.png")
    mark.save(HERE / "nova-kiosk.ico", format="ICO", sizes=[(size, size) for size in ICON_SIZES])
    print(f"派生完成：logo 1280x400 · mark 512x512 · ico {','.join(map(str, ICON_SIZES))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
