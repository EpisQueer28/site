"""Builds the web versions of the logo from the two source JPGs.

Outputs (in assets/img/), sized at 2x their largest display size:
  logo-texte.webp       logo with text, transparent background (site header,
                        shown up to 136px wide)
  logo-simple.webp      logo without text, transparent background
  favicon-64.png        square favicon, transparent background
  apple-touch-icon.png  180px icon on the site background colour (iOS)
  wheat-<color>.webp    logo without text, grains recoloured in one colour,
                        black ink lines kept (section icons, up to 48px wide)

Requires Pillow and NumPy:  pip install pillow numpy
Usage: python3 tools/process-logo.py
"""
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image

IMG = Path(__file__).resolve().parent.parent / "assets" / "img"

# Keep in sync with tokens.css
RAINBOW = {
    "red": "#E5483B",
    "orange": "#FF7A30",
    "yellow": "#FFDD2E",
    "green": "#19A462",
    "blue": "#2F5DB8",
    "purple": "#7B55B0",
    "pink": "#FF4FAE",
}
BG = "#F8F2EA"
INK = np.array([16, 10, 11], float)  # colour of the logo's outlines
WORK = 1024  # working resolution (px, longest side)


def hex_rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def load(name):
    """Load a source JPG, crop it to its drawing, scale to working size."""
    img = Image.open(IMG / name).convert("RGB")
    a = np.asarray(img).min(2)
    ys, xs = np.nonzero(a < 200)
    m = 24
    box = (max(xs.min() - m, 0), max(ys.min() - m, 0), min(xs.max() + m, img.width), min(ys.max() + m, img.height))
    img = img.crop(box)
    scale = WORK / max(img.size)
    img = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
    return np.asarray(img).astype(float)


def background_mask(rgb):
    """Near-white regions that are pure white on average (paper and the
    spaces between the strokes). The white stripe of the trans flag is
    slightly bluish (248, 248, 251) and is kept."""
    light = rgb.min(2) >= 244
    h, w = light.shape
    bg = np.zeros_like(light)
    seen = np.zeros_like(light)
    for y0, x0 in zip(*np.nonzero(light)):
        if seen[y0, x0]:
            continue
        comp, queue = [], deque([(y0, x0)])
        seen[y0, x0] = True
        while queue:
            y, x = queue.popleft()
            comp.append((y, x))
            for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= ny < h and 0 <= nx < w and light[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    queue.append((ny, nx))
        ys, xs = zip(*comp)
        if rgb[ys, xs].min(1).mean() >= 252.5:
            bg[ys, xs] = True
    return bg


def dilate(mask, r):
    out = mask.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            out |= np.roll(np.roll(mask, dy, 0), dx, 1)
    return out


def cut_out(rgb):
    """RGBA with a transparent background. Anti-aliased pixels between ink
    and paper become ink with partial alpha, so no white halo remains."""
    bg = background_mask(rgb)
    lum = rgb.mean(2)
    chroma = rgb.max(2) - rgb.min(2)
    edge = dilate(bg, 2) & ~bg & (chroma < 30)
    alpha = np.ones(lum.shape)
    alpha[bg] = 0
    alpha[edge] = np.clip((255 - lum[edge]) / (255 - INK.mean()), 0, 1)
    out = rgb.copy()
    out[edge] = INK
    return out, alpha, bg | edge


def recolour(rgb, alpha, outside, colour):
    """Grains in one colour, ink kept. A pixel's ink weight comes from its
    brightest channel: the outlines are near 16, every fill is above 50."""
    v = rgb.max(2)
    w = np.clip(1 - (v - 16) / 36, 0, 1)[..., None]
    out = w * INK + (1 - w) * hex_rgb(colour)
    out[outside] = INK
    return out, alpha


def to_image(rgb, alpha):
    a = np.dstack([rgb, alpha * 255]).round().clip(0, 255).astype(np.uint8)
    return Image.fromarray(a, "RGBA")


def fit(img, width):
    return img.resize((width, round(img.height * width / img.width)), Image.LANCZOS)


def square(img, size, bg=None):
    side = max(img.size)
    canvas = Image.new("RGBA", (side, side), bg or (0, 0, 0, 0))
    canvas.alpha_composite(img, ((side - img.width) // 2, (side - img.height) // 2))
    return canvas.resize((size, size), Image.LANCZOS)


def save(img, name):
    if name.endswith(".webp"):
        img.save(IMG / name, quality=88, method=6)
    else:
        img.save(IMG / name, optimize=True)
    print("✓ assets/img/" + name, img.size, f"{(IMG / name).stat().st_size // 1024} Ko")


texte = load("logo-texte.jpg")
rgb, alpha, _ = cut_out(texte)
save(fit(to_image(rgb, alpha), 272), "logo-texte.webp")

simple = load("logo-simple.jpg")
rgb, alpha, outside = cut_out(simple)
logo = to_image(rgb, alpha)
save(fit(logo, 272), "logo-simple.webp")
save(square(logo, 64), "favicon-64.png")
save(square(logo, 180, tuple(hex_rgb(BG).astype(int)) + (255,)), "apple-touch-icon.png")

for name, colour in RAINBOW.items():
    save(fit(to_image(*recolour(simple, alpha, outside, colour)), 96), f"wheat-{name}.webp")
