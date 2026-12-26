#!/usr/bin/env python3
"""
Render Sandeep's (@youknowme19) editorial bento-grid animated SVGs into cards/.
Inspired by subhwastaken's Three Worlds bento system:
- Editorial paper (#f3f3f1), ink (#111111), electric blue (#2f55ff), red (#ef3b2d), amber (#ffc81a)
- Embedded SIL OFL WOFF fonts (Instrument Serif, Geist, Geist Mono)
- Live data from data/contributions.json
"""

from __future__ import annotations

import base64
import datetime
import json
import os
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "contributions.json"
OUT_DIR = ROOT / "cards"
FONTS_DIR = ROOT / "fonts"
ICONS_DIR = ROOT / "icons"
ASCII_PATH = ROOT / "cards" / "ascii-pfp.svg"
PFP_PATH = ROOT / "assets" / "pfp.jpg"

PAPER = "#f3f3f1"
PAPER_DEEP = "#e5e5e0"
INK = "#111111"
INK_SOFT = "#3a3a3c"
MUTED = "#6e6e73"
RULE = "#dcdcd7"
BLUE = "#2f55ff"
RED = "#ef3b2d"
AMBER = "#ffc81a"

W = 880
GAP = 12
BOTTOM = 12

SERIF = "'Instrument Serif', Georgia, serif"
SANS = "Geist, system-ui, -apple-system, sans-serif"
MONO = "'Geist Mono', ui-monospace, SFMono-Regular, Menlo, monospace"

FONT_FILES = {
    "serif": ("Instrument Serif", "normal", 400, "serif-400.woff"),
    "serif-i": ("Instrument Serif", "italic", 400, "serif-italic.woff"),
    "sans": ("Geist", "normal", 400, "geist-400.woff"),
    "sans-b": ("Geist", "normal", 600, "geist-600.woff"),
    "mono": ("Geist Mono", "normal", 400, "geistmono-400.woff"),
}

BASE_CSS = """
@keyframes rise{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
@keyframes fade{from{opacity:0}to{opacity:1}}
@keyframes grow{from{transform:scaleY(0)}to{transform:scaleY(1)}}
@keyframes pop{0%{opacity:0;transform:scale(.3)}70%{opacity:1;transform:scale(1.12)}100%{opacity:1;transform:none}}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.25}}
@keyframes nudge{0%,100%{transform:none}50%{transform:translateX(4px)}}
@keyframes nudgeup{0%,100%{transform:none}50%{transform:translate(3px,-3px)}}
@keyframes tilein{0%{opacity:0;transform:translateY(40px) scale(.75)}65%{opacity:1;transform:translateY(-4px) scale(1.03)}100%{opacity:1;transform:none}}
.r{opacity:0;animation:rise .75s cubic-bezier(.2,.7,.2,1) both;transform-box:fill-box}
.f{opacity:0;animation:fade .8s ease-out both}
.g{transform-box:fill-box;transform-origin:bottom;transform:scaleY(0);animation:grow .75s cubic-bezier(.2,.7,.2,1) both}
.p{opacity:0;transform-box:fill-box;transform-origin:center;animation:pop .38s ease-out both}
.live{animation:pulse 1.6s ease-in-out infinite}
.nu{transform-box:fill-box;animation:nudgeup 1.8s ease-in-out infinite}
.ti{opacity:0;transform-box:fill-box;transform-origin:50% 60%;animation:tilein .85s cubic-bezier(.2,.8,.2,1) both}
@media (prefers-reduced-motion: reduce){.r,.f,.g,.p,.live,.nu,.ti{animation:none!important;opacity:1!important;transform:none!important}}
"""


def font_face(keys: list[str]) -> str:
    out = []
    for k in keys:
        fam, style, weight, fn = FONT_FILES[k]
        b64 = base64.b64encode((FONTS_DIR / fn).read_bytes()).decode("ascii")
        out.append(
            f"@font-face{{font-family:'{fam}';font-style:{style};font-weight:{weight};"
            f"src:url(data:font/woff;base64,{b64}) format('woff')}}"
        )
    return "".join(out)


def wrap_svg(w: float, h: float, body: str, fonts: list[str], label: str, left: float = 0, right: float = 0, bottom: int = BOTTOM) -> str:
    if left:
        body = f'<g transform="translate({left:.3f} 0)">{body}</g>'
    tw, th = w + left + right, h + bottom
    css = font_face(fonts) + BASE_CSS
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{tw:.3f}" height="{th}" viewBox="0 0 {tw:.3f} {th}" '
        f'role="img" aria-label="{escape(label)}"><title>{escape(label)}</title><style>{css}</style>{body}</svg>'
    )


def render_hero(data: dict) -> str:
    h = 336
    # Extract inner body of ascii-pfp.svg
    ascii_raw = ASCII_PATH.read_text(encoding="utf-8")
    m = re.search(r"<svg[^>]*>(.*)</svg>", ascii_raw, re.S)
    ascii_inner = m.group(1) if m else ""

    pfp_b64 = base64.b64encode(PFP_PATH.read_bytes()).decode("ascii")
    total = data.get("total", 0)
    longest = data.get("longest_streak", {}).get("length", 0)

    body = f"""
    <rect width="{W}" height="{h}" rx="14" fill="{PAPER}"/>
    <g class="f" style="animation-delay:0.05s">
      <circle cx="34" cy="34" r="4.5" fill="{BLUE}" class="live"/>
      <text x="48" y="38" font-family="{MONO}" font-size="12" letter-spacing="1.2" fill="{MUTED}">YOUKNOWME19 · SYSTEMS &amp; AI</text>
    </g>

    <!-- Editorial Typography Left -->
    <g class="r" style="animation-delay:0.15s">
      <text x="32" y="114" font-family="{SERIF}" font-size="68" fill="{INK}">Sandeep</text>
      <text x="242" y="114" font-family="{SERIF}" font-style="italic" font-size="68" fill="{BLUE}">.</text>
    </g>

    <g class="r" style="animation-delay:0.28s">
      <text x="34" y="154" font-family="{SANS}" font-size="16" font-weight="600" fill="{INK_SOFT}">AI Systems, LLVM Compilers &amp; Neuro-Symbolic Security</text>
      <text x="34" y="180" font-family="{SANS}" font-size="14" fill="{MUTED}">Building GNN-guided fuzzers (angr + Z3), compiler phase-ordering</text>
      <text x="34" y="200" font-family="{SANS}" font-size="14" fill="{MUTED}">doctors, and featherweight on-device AI applications.</text>
    </g>

    <!-- PFP + Metrics Strip Bottom Left -->
    <g class="r" style="animation-delay:0.42s">
      <defs><clipPath id="hp"><circle cx="54" cy="272" r="22"/></clipPath></defs>
      <circle cx="54" cy="272" r="24" fill="none" stroke="{BLUE}" stroke-width="2"/>
      <image href="data:image/jpeg;base64,{pfp_b64}" x="32" y="250" width="44" height="44" preserveAspectRatio="xMidYMid slice" clip-path="url(#hp)"/>
      <text x="88" y="268" font-family="{SANS}" font-size="13.5" font-weight="600" fill="{INK}">@youknowme19</text>
      <text x="88" y="286" font-family="{MONO}" font-size="11.5" fill="{MUTED}">{total} contribs/yr · {longest}d best streak · 43+ repos</text>
    </g>

    <!-- Terminal ASCII Portrait Right -->
    <g class="r" style="animation-delay:0.22s" transform="translate(494, 20)">
      <rect width="364" height="296" rx="12" fill="#0d1117" stroke="#30363d" stroke-width="1.2"/>
      <circle cx="18" cy="16" r="4.5" fill="#ef4444"/>
      <circle cx="33" cy="16" r="4.5" fill="#facc15"/>
      <circle cx="48" cy="16" r="4.5" fill="#22c55e"/>
      <text x="182" y="19" text-anchor="middle" font-family="{MONO}" font-size="10.5" fill="#7d8590">pfp.jpg --ascii --noir</text>
      <line x1="0" y1="30" x2="364" y2="30" stroke="#21262d" stroke-width="1"/>
      <g transform="translate(10, 34) scale(0.99, 0.80)">
        {ascii_inner}
      </g>
    </g>
    """
    return wrap_svg(W, h, body, ["serif", "serif-i", "sans", "sans-b", "mono"], "Sandeep — AI & Systems Engineer")


def render_heatmap(data: dict) -> str:
    h = 192
    days = data.get("days", [])
    total = data.get("total", 0)
    shades = [PAPER_DEEP, "#bfdbfe", "#60a5fa", "#2f55ff", "#1e3a8a"]

    # Group into columns of 7 days
    start_pad = 0
    if days:
        dt = datetime.datetime.strptime(days[0]["date"], "%Y-%m-%d")
        start_pad = (dt.weekday() + 1) % 7  # Sun=0

    cells_svg = []
    cell_sz = 12
    gap = 3.2
    ox, oy = 32, 62
    for i, d in enumerate(days):
        pos = i + start_pad
        col = pos // 7
        row = pos % 7
        if col >= 53:
            continue
        x = ox + col * (cell_sz + gap)
        y = oy + row * (cell_sz + gap)
        lvl = min(4, max(0, int(d.get("level", 0))))
        delay = 0.25 + col * 0.015
        cells_svg.append(
            f'<rect class="p" style="animation-delay:{delay:.3f}s" x="{x:.1f}" y="{y:.1f}" '
            f'width="{cell_sz}" height="{cell_sz}" rx="3" fill="{shades[lvl]}"/>'
        )

    body = f"""
    <rect width="{W}" height="{h}" rx="14" fill="{PAPER}"/>
    <g class="f" style="animation-delay:0.2s">
      <text x="32" y="36" font-family="{MONO}" font-size="12" letter-spacing="1.2" fill="{MUTED}">CONTRIBUTIONS · LAST 365 DAYS</text>
      <text x="{W - 32}" y="36" text-anchor="end" font-family="{SANS}" font-size="15" font-weight="600" fill="{INK}">{total:,} total</text>
    </g>
    {''.join(cells_svg)}
    """
    return wrap_svg(W, h, body, ["sans-b", "mono"], f"Contribution Heatmap: {total} contributions")


def render_activity(data: dict) -> str:
    h = 208
    monthly = data.get("monthly", [])[-12:]
    max_c = max([m["count"] for m in monthly] + [1])
    cur_streak = data.get("current_streak", {}).get("length", 0)
    long_streak = data.get("longest_streak", {}).get("length", 0)
    best = data.get("best_day", {})

    bars = []
    bx0 = 36
    bw = 28
    bgap = 12
    max_bh = 94
    base_y = 158
    for i, m in enumerate(monthly):
        bh = max(6, int((m["count"] / max_c) * max_bh))
        x = bx0 + i * (bw + bgap)
        y = base_y - bh
        col = BLUE if m["count"] == max_c else "#93c5fd"
        delay = 0.35 + i * 0.04
        bars.append(
            f'<rect class="g" style="animation-delay:{delay:.2f}s" x="{x}" y="{y}" width="{bw}" height="{bh}" rx="5" fill="{col}"/>'
            f'<text x="{x + bw / 2}" y="{base_y + 18}" text-anchor="middle" font-family="{MONO}" font-size="10.5" fill="{MUTED}">{escape(m["label"])}</text>'
        )

    body = f"""
    <rect width="{W}" height="{h}" rx="14" fill="{PAPER}"/>
    <text x="34" y="36" font-family="{MONO}" font-size="12" letter-spacing="1.2" fill="{MUTED}">ACTIVITY BREAKDOWN · 12 MONTHS</text>
    {''.join(bars)}
    <line x1="538" y1="28" x2="538" y2="{h - 28}" stroke="{RULE}" stroke-width="1"/>
    <g class="r" style="animation-delay:0.5s" transform="translate(568, 46)">
      <text x="0" y="14" font-family="{MONO}" font-size="11" fill="{MUTED}">CURRENT STREAK</text>
      <text x="0" y="42" font-family="{SERIF}" font-size="34" fill="{INK}">{cur_streak} days</text>

      <text x="155" y="14" font-family="{MONO}" font-size="11" fill="{MUTED}">LONGEST STREAK</text>
      <text x="155" y="42" font-family="{SERIF}" font-size="34" fill="{BLUE}">{long_streak} days</text>

      <text x="0" y="88" font-family="{MONO}" font-size="11" fill="{MUTED}">BUSIEST DAY</text>
      <text x="0" y="116" font-family="{SANS}" font-size="20" font-weight="600" fill="{INK}">{best.get("count", 0)} commits <tspan font-size="13" fill="{MUTED}" font-weight="400">({best.get("date", "")})</tspan></text>
    </g>
    """
    return wrap_svg(W, h, body, ["serif", "sans", "sans-b", "mono"], "Activity Breakdown")


def render_techstack() -> str:
    h = 188
    items = [
        ("Python", "python.svg"),
        ("TypeScript", "typescript.svg"),
        ("React", "react.svg"),
        ("Next.js", "nextjs.svg"),
        ("FastAPI", "fastapi.svg"),
        ("Node.js", "nodejs.svg"),
        ("PostgreSQL", "postgresql.svg"),
        ("MongoDB", "mongodb.svg"),
        ("Docker", "docker.svg"),
        ("AI / LLMs", "openai.svg"),
        ("Rust", "rust.svg"),
        ("Actions", "githubactions.svg"),
    ]
    tiles = []
    tw, th = 60, 74
    gap = 8
    ox = 34
    for i, (label, fn) in enumerate(items):
        x = ox + i * (tw + gap)
        y = 66
        icon_path = ICONS_DIR / fn
        icon_inner = ""
        if icon_path.exists():
            raw = icon_path.read_text(encoding="utf-8")
            m = re.search(r"<svg[^>]*viewBox=\"([^\"]+)\"[^>]*>(.*)</svg>", raw, re.S)
            if m:
                vb = m.group(1).split()
                vw = float(vb[2]) if len(vb) >= 3 else 24.0
                sc = 26.0 / vw
                icon_inner = f'<g transform="translate({x + 17:.1f}, {y + 12:.1f}) scale({sc:.4f})" fill="{INK}">{m.group(2)}</g>'
        delay = 0.2 + i * 0.045
        tiles.append(
            f'<g class="ti" style="animation-delay:{delay:.3f}s">'
            f'<rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="10" fill="#ffffff" stroke="{RULE}" stroke-width="1"/>'
            f'{icon_inner}'
            f'<text x="{x + tw / 2}" y="{y + 58}" text-anchor="middle" font-family="{MONO}" font-size="9.5" fill="{INK_SOFT}">{escape(label)}</text>'
            f'</g>'
        )

    body = f"""
    <rect width="{W}" height="{h}" rx="14" fill="{PAPER}"/>
    <text x="34" y="36" font-family="{MONO}" font-size="12" letter-spacing="1.2" fill="{MUTED}">TECH ARSENAL · SYSTEMS, AI &amp; WEB</text>
    <text x="{W - 34}" y="36" text-anchor="end" font-family="{MONO}" font-size="11.5" fill="{BLUE}">C++ · LLVM · PyTorch · Z3 · angr</text>
    {''.join(tiles)}
    """
    return wrap_svg(W, h, body, ["mono"], "Tech Stack & Toolkit")


def render_game_card() -> str:
    w = 582.667
    h = 240
    body = f"""
    <defs>
      <clipPath id="gclip"><rect x="24" y="52" width="534.667" height="164" rx="10"/></clipPath>
    </defs>
    <rect width="{w:.3f}" height="{h}" rx="14" fill="{PAPER}"/>
    <g class="f" style="animation-delay:0.2s">
      <circle cx="34" cy="30" r="4" fill="{RED}" class="live"/>
      <text x="46" y="34" font-family="{MONO}" font-size="12" letter-spacing="1" fill="{MUTED}">ARCADE · GHOST PROTOCOL</text>
      <text x="540" y="34" text-anchor="end" font-family="{MONO}" font-size="12" fill="{BLUE}">PLAY 60FPS</text>
      <text class="nu" x="546" y="34" font-family="{MONO}" font-size="12" fill="{BLUE}">&#8599;</text>
    </g>

    <g clip-path="url(#gclip)">
      <rect x="24" y="52" width="534.667" height="164" rx="10" fill="#0d1117" stroke="#30363d" stroke-width="1"/>
      <!-- Neon Maze Corridor -->
      <rect x="64" y="78" width="120" height="20" rx="5" fill="#1e1b4b" stroke="{BLUE}" stroke-width="1.2"/>
      <rect x="230" y="78" width="150" height="20" rx="5" fill="#1e1b4b" stroke="{BLUE}" stroke-width="1.2"/>
      <rect x="420" y="78" width="100" height="20" rx="5" fill="#1e1b4b" stroke="{BLUE}" stroke-width="1.2"/>
      <rect x="110" y="168" width="360" height="20" rx="5" fill="#1e1b4b" stroke="#22d3ee" stroke-opacity="0.6" stroke-width="1.2"/>

      <!-- Pellets & Power Core -->
      <circle cx="110" cy="134" r="3" fill="#e2e8f0"/>
      <circle cx="160" cy="134" r="3" fill="#e2e8f0"/>
      <circle cx="210" cy="134" r="3" fill="#e2e8f0"/>
      <circle cx="260" cy="134" r="3" fill="#e2e8f0"/>
      <circle cx="310" cy="134" r="7" fill="#22d3ee">
        <animate attributeName="r" values="5.5;8.5;5.5" dur="1.1s" repeatCount="indefinite"/>
      </circle>
      <circle cx="360" cy="134" r="3" fill="#e2e8f0"/>
      <circle cx="410" cy="134" r="3" fill="#e2e8f0"/>
      <circle cx="460" cy="134" r="3" fill="#e2e8f0"/>

      <!-- Animated Pac-Runner -->
      <g>
        <animateTransform attributeName="transform" type="translate" values="60,134; 510,134; 60,134" dur="5.2s" repeatCount="indefinite"/>
        <path d="M 0 0 L 12 -9 A 14 14 0 1 0 12 9 Z" fill="{AMBER}"/>
      </g>

      <!-- Animated Ghosts -->
      <g>
        <animateTransform attributeName="transform" type="translate" values="500,134; 120,134; 500,134" dur="6.2s" repeatCount="indefinite"/>
        <path d="M -12 10 L -12 -3 A 12 12 0 0 1 12 -3 L 12 10 L 7 6 L 0 10 L -7 6 Z" fill="{RED}"/>
        <circle cx="-4" cy="-3" r="3" fill="#fff"/><circle cx="4" cy="-3" r="3" fill="#fff"/>
        <circle cx="-5" cy="-3" r="1.5" fill="#000"/><circle cx="3" cy="-3" r="1.5" fill="#000"/>
      </g>
      <g>
        <animateTransform attributeName="transform" type="translate" values="180,198; 440,198; 180,198" dur="4.6s" repeatCount="indefinite"/>
        <path d="M -11 9 L -11 -3 A 11 11 0 0 1 11 -3 L 11 9 L 6 5 L 0 9 L -6 5 Z" fill="#22d3ee"/>
        <circle cx="-4" cy="-3" r="2.8" fill="#fff"/><circle cx="4" cy="-3" r="2.8" fill="#fff"/>
        <circle cx="-3" cy="-3" r="1.4" fill="#000"/><circle cx="5" cy="-3" r="1.4" fill="#000"/>
      </g>
    </g>
    """
    return wrap_svg(w, h, body, ["mono"], "Play Ghost Protocol 60FPS Arcade", right=4)


def render_views_card(data: dict) -> str:
    w = 285.333
    h = 240
    views = data.get("profile_views", 128)
    total = data.get("total", 999)
    body = f"""
    <rect width="{w:.3f}" height="{h}" rx="14" fill="{PAPER}"/>
    <text x="26" y="34" font-family="{MONO}" font-size="11.5" letter-spacing="1.2" fill="{MUTED}">PROFILE VIEWS</text>
    <text x="26" y="106" font-family="{SERIF}" font-size="62" fill="{INK}">{views:,}</text>
    <line x1="26" y1="136" x2="{w - 26:.1f}" y2="136" stroke="{RULE}" stroke-width="1"/>
    <text x="26" y="168" font-family="{MONO}" font-size="11" fill="{MUTED}">365D CONTRIBUTIONS</text>
    <text x="26" y="202" font-family="{SANS}" font-size="24" font-weight="600" fill="{BLUE}">{total:,} commits</text>
    """
    return wrap_svg(w, h, body, ["serif", "sans-b", "mono"], "Profile Views & Contributions", left=8)


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "hero.svg").write_text(render_hero(data), encoding="utf-8")
    (OUT_DIR / "heatmap.svg").write_text(render_heatmap(data), encoding="utf-8")
    (OUT_DIR / "activity.svg").write_text(render_activity(data), encoding="utf-8")
    (OUT_DIR / "techstack.svg").write_text(render_techstack(), encoding="utf-8")
    (OUT_DIR / "game.svg").write_text(render_game_card(), encoding="utf-8")
    (OUT_DIR / "views.svg").write_text(render_views_card(data), encoding="utf-8")
    print("Rendered all 6 bento cards into cards/")


if __name__ == "__main__":
    main()
