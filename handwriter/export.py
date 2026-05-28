"""Утилиты экспорта рендеренных страниц."""
from __future__ import annotations
from pathlib import Path
from typing import List
from PIL import Image


def export_png_series(pages: List[Image.Image], out_dir: Path,
                      basename: str) -> List[Path]:
    """Сохраняет страницы как basename_001.png, basename_002.png и т.д."""
    out_dir.mkdir(parents=True, exist_ok=True)
    paths: List[Path] = []
    for i, img in enumerate(pages, 1):
        p = out_dir / f"{basename}_{i:03d}.png"
        img.save(p, "PNG")
        paths.append(p)
    return paths


def export_pdf(pages: List[Image.Image], out_path: Path,
               dpi: int = 200) -> Path:
    """Сохраняет страницы в один PDF.

    Использует Pillow напрямую (без reportlab). Все страницы
    конвертируются в RGB (PDF не поддерживает альфа).
    """
    if not pages:
        raise ValueError("Нет страниц для экспорта")

    out_path.parent.mkdir(parents=True, exist_ok=True)

    # Pillow требует RGB или L для PDF
    converted = []
    for img in pages:
        if img.mode in ("RGBA", "P"):
            bg = Image.new("RGB", img.size, "white")
            if img.mode == "RGBA":
                bg.paste(img, mask=img.split()[-1])
            else:
                bg.paste(img.convert("RGB"))
            converted.append(bg)
        elif img.mode != "RGB":
            converted.append(img.convert("RGB"))
        else:
            converted.append(img)

    first, rest = converted[0], converted[1:]
    first.save(
        out_path,
        "PDF",
        save_all=True,
        append_images=rest,
        resolution=float(dpi),
    )
    return out_path


def open_in_explorer(path: Path):
    """Открыть папку/файл в системном файловом менеджере."""
    import sys, subprocess, os
    p = str(path)
    try:
        if sys.platform.startswith("win"):
            if path.is_dir():
                os.startfile(p)  # type: ignore[attr-defined]
            else:
                subprocess.Popen(["explorer", "/select,", p])
        elif sys.platform == "darwin":
            subprocess.Popen(["open", "-R", p] if path.is_file()
                             else ["open", p])
        else:
            subprocess.Popen(["xdg-open",
                              p if path.is_dir() else str(path.parent)])
    except Exception:
        pass