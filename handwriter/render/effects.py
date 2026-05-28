"""Графические эффекты: шум бумаги, кляксы, выцветание букв."""
import random
from PIL import Image, ImageDraw, ImageFilter


def apply_paper_noise(img: Image.Image, intensity: int = 8):
    """Добавляет лёгкий шум на бумагу для эффекта неровного тона."""
    w, h = img.size
    px = img.load()
    rng = random.Random()  # системный сид — шум не должен повторяться
    for _ in range(w * h // 80):
        x = rng.randint(0, w - 1)
        y = rng.randint(0, h - 1)
        r, g, b = px[x, y]
        d = rng.randint(-intensity, intensity)
        px[x, y] = (
            max(0, min(255, r + d)),
            max(0, min(255, g + d)),
            max(0, min(255, b + d)),
        )


def draw_smudge(img: Image.Image, x: int, y: int, color, rng: random.Random):
    """Маленькая клякса возле точки (x, y)."""
    size = rng.randint(2, 5)
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    d.ellipse(
        [x - size, y - size, x + size, y + size],
        fill=(*color, rng.randint(60, 140)),
    )
    overlay = overlay.filter(ImageFilter.GaussianBlur(1.2))
    img.paste(overlay, (0, 0), overlay)