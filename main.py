import sys
import os
from dataclasses import dataclass
from typing import List

from PyQt6.QtGui import (
    QGuiApplication, QFontDatabase, QFont, QImage, QPainter, QColor
)
from PyQt6.QtCore import Qt, QRect

# ---------- Config ----------
FONT_FILES = {
    "fa":       "fonts\keenicons-outline.ttf",
}

@dataclass
class IconSpec:
    name: str
    glyph: str
    font_key: str
    color: str = "#2C3E50"

ICONS: List[IconSpec] = [
    IconSpec(name="demo",     glyph="\ueb34", font_key="fa"),
    IconSpec(name="analyze",  glyph="\uf080", font_key="fa"),
    IconSpec(name="settings", glyph="\ueabf", font_key="fa"),
    IconSpec(name="sensor", glyph="\ueab9", font_key="fa"),
    IconSpec(name="console", glyph="\ueaae", font_key="fa"),
    IconSpec(name="refresh", glyph="\u21BB", font_key="fa"),
]

SIZES: List[int] = [32, 64, 128, 256]
PADDING_FRACTION = 0.25
EXPORT_DIR = "export"


# ---------- Helpers ----------
def ensure_dir(path: str):
    os.makedirs(path, exist_ok=True)

def load_fonts() -> dict:
    """Load TTFs and return {font_key: family_name} used by QFont."""
    families = {}
    for key, path in FONT_FILES.items():
        if not os.path.exists(path):
            raise FileNotFoundError(f"Font file not found for '{key}': {path}")
        fid = QFontDatabase.addApplicationFont(path)
        if fid == -1:
            raise RuntimeError(f"Failed to load font: {path}")
        fams = QFontDatabase.applicationFontFamilies(fid)
        if not fams:
            raise RuntimeError(f"No families found in font: {path}")
        families[key] = fams[0]
    return families

def render_icon_png(
    family: str,
    glyph: str,
    size_px: int,
    color: str,
    padding_fraction: float,
    out_path: str
):
    pad = int(round(size_px * padding_fraction))
    w = size_px + 2 * pad
    h = size_px + 2 * pad

    img = QImage(w, h, QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(Qt.GlobalColor.transparent)

    font = QFont(family)
    font.setPixelSize(size_px)

    painter = QPainter(img)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
    painter.setPen(QColor(color))
    painter.setFont(font)

    rect = QRect(0, 0, w, h)
    painter.drawText(rect, int(Qt.AlignmentFlag.AlignCenter), glyph)
    painter.end()

    if not img.save(out_path):
        raise RuntimeError(f"Failed to save: {out_path}")

def main():
    app = QGuiApplication(sys.argv)

    ensure_dir(EXPORT_DIR)
    families = load_fonts()

    for icon in ICONS:
        family = families.get(icon.font_key)
        if not family:
            raise KeyError(f"Font key '{icon.font_key}' not loaded.")
        for sz in SIZES:
            out = os.path.join(EXPORT_DIR, f"{icon.name}_{sz}.png")
            render_icon_png(
                family=family,
                glyph=icon.glyph,
                size_px=sz,
                color=icon.color,
                padding_fraction=PADDING_FRACTION,
                out_path=out
            )
            print(f"✔ wrote {out}")

    return 0

if __name__ == "__main__":
    sys.exit(main())
