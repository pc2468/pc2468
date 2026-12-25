"""Draw the terminal card in the README:  python scripts/card.py

Reads assets/cat.webp, writes assets/card.svg. Edit INFO to change the text.
Each character stands for one block of the picture: brighter block, denser
character. Orange and red blocks (eyes, tie) keep their colour.
"""
from html import escape
from itertools import groupby
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).parents[1]
RAMP = " .,:;i1tfLCG08@"
COLS, ROWS = 62, 31
CW, LH = 7.25, 14.5          # character width and line height [px]
GREY, ORANGE, RED = "#c9c9c9", "#ffa531", "#ff5548"
INFO = [
    ("prathamesh@lmu", None),
    ("Study", "MSc Astrophysics, LMU Munich"),
    ("OS", "Arch, btw"),
    ("Now", "figuring out OpenGadget3"),
    ("Exploring", "N-body, large-scale structure"),
    ("", ""),
    ("Languages", "Python, C, C++, LaTeX"),
    ("Learning", "Julia"),
    ("Tools", "CAMB, CIGALE, Geant4"),
    ("", ""),
    ("Hobbies", "photography, TikZ"),
    ("", ""),
    ("Web", "pc2468.github.io"),
    ("Email", "Prathamesh.Changde@campus.lmu.de"),
    ("LinkedIn", "in/pc2468"),
]


def cat():
    """Return ROWS lines of (character, colour) pairs."""
    im = Image.open(ROOT / "assets/cat.webp").convert("RGB")
    im = im.resize((COLS, ROWS), Image.Resampling.LANCZOS)
    grey = ImageOps.autocontrast(im.convert("L"), cutoff=(0, 1))
    lines = []
    for y in range(ROWS):
        line = []
        for x in range(COLS):
            v = (grey.getpixel((x, y)) / 255) ** 0.55
            r, g, b = im.getpixel((x, y))
            strong = r > 70 and r > 1.7 * b
            colour = (ORANGE if g > 0.35 * r else RED) if strong else GREY
            line.append((RAMP[min(int(v * len(RAMP)), len(RAMP) - 1)], colour))
        lines.append(line)
    return lines


def text(x, y, runs):
    spans = "".join(f'<tspan fill="{c}">{escape(t)}</tspan>' for t, c in runs)
    return f'<text x="{x}" y="{y:.1f}" xml:space="preserve">{spans}</text>'


def main():
    out, top = [], 34
    for i, line in enumerate(cat()):
        runs = [("".join(ch for ch, _ in g), c) for c, g in groupby(line, key=lambda p: p[1])]
        out.append(text(16, top + i * LH, runs))
    x, y = 16 + COLS * CW + 22, top + 4 * LH
    for key, value in INFO:
        if value is None:
            out.append(text(x, y, [(key, ORANGE)]))
            y += LH
            out.append(text(x, y, [("-" * len(key), GREY)]))
        elif key:
            out.append(text(x, y, [(f"{key:<11}", RED), (value, "#eeeeee")]))
        y += LH * 1.2
    w, h = 840, int(top + ROWS * LH + 4)
    label = "; ".join(f"{k}: {v}" for k, v in INFO if v)
    (ROOT / "assets/card.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">\n'
        "<style>text{font:12px ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace}</style>\n"
        f'<rect width="{w}" height="{h}" rx="6" fill="#111"/>\n' + "\n".join(out) + "\n</svg>\n")


if __name__ == "__main__":
    main()
