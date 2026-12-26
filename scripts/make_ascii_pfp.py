#!/usr/bin/env python3
"""
Convert assets/pfp.jpg into a crisp, properly proportioned typing-in ASCII-art SVG.
"""

from __future__ import annotations

import html
from pathlib import Path
from PIL import Image, ImageEnhance

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "pfp.jpg"
OUT = ROOT / "cards" / "ascii-pfp.svg"

# 1:1 square pfp -> 54 cols x 27 rows with char aspect ~1:2 -> ~270x220
COLS = 54
ROWS = 26
RAMP = "  .`:-=+*cs#%@"


def build_ascii_group() -> tuple[str, float, float]:
    im = Image.open(SRC).convert("L")
    im = ImageEnhance.Contrast(im).enhance(1.38)
    im = im.resize((COLS, ROWS), Image.Resampling.LANCZOS)
    px = im.load()

    cell_w = 5.4
    cell_h = 9.0
    art_w = COLS * cell_w
    art_h = ROWS * cell_h

    row_dur = 3.8 / ROWS
    lines = []
    for y in range(ROWS):
        chars = []
        for x in range(COLS):
            lum = px[x, y] / 255.0
            if lum < 0.14:
                chars.append(" ")
            else:
                idx = min(len(RAMP) - 1, int(lum * (len(RAMP) - 1)))
                chars.append(RAMP[idx])
        text = "".join(chars).rstrip()
        if not text:
            continue
        t0 = y * row_dur
        t1 = t0 + row_dur
        lines.append(
            f'<clipPath id="ac{y}"><rect x="0" y="{y * cell_h:.1f}" width="0" height="{cell_h + 1:.1f}">'
            f'<animate attributeName="width" from="0" to="{art_w:.1f}" begin="{t0:.3f}s" dur="{row_dur:.3f}s" fill="freeze"/>'
            f'</rect></clipPath>'
        )
        lines.append(
            f'<text x="0" y="{y * cell_h + 7.2:.1f}" clip-path="url(#ac{y})" '
            f'font-family="\'Geist Mono\', ui-monospace, Menlo, monospace" font-size="8.4" '
            f'fill="#e2e8f0" xml:space="preserve">{html.escape(text)}</text>'
        )
        lines.append(
            f'<rect x="0" y="{y * cell_h + 0.5:.1f}" width="5" height="7.5" fill="#22d3ee" opacity="0">'
            f'<set attributeName="opacity" to="1" begin="{t0:.3f}s" end="{t1:.3f}s"/>'
            f'<animate attributeName="x" from="0" to="{len(text) * cell_w:.1f}" begin="{t0:.3f}s" dur="{row_dur:.3f}s" fill="freeze"/>'
            f'</rect>'
        )

    return "\n".join(lines), art_w, art_h


def main() -> None:
    body, w, h = build_ascii_group()
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.1f} {h:.1f}" width="{w:.1f}" height="{h:.1f}">\n'
        f'{body}\n</svg>'
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(svg, encoding="utf-8")
    print(f"Wrote {OUT} ({w:.1f}x{h:.1f})")


if __name__ == "__main__":
    main()
