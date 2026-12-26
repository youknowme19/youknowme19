#!/usr/bin/env python3
"""
Render Sandeep's (@youknowme19) Dark Obsidian & Neon Cyan/Violet Asymmetric Bento Grid SVGs.
"""

from __future__ import annotations

import base64
import datetime
import json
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

# User Palette: Deep Navy (#003049), Warm Cream (#FDF0D5), Crimson (#C1121F / #E63946), Steel/Aqua (#669BBC / #A8DADC)
BG = "#003049"
SURFACE = "#083a55"
BORDER = "#1c5575"
INK = "#FDF0D5"
INK_SOFT = "#F1FAEE"
MUTED = "#A8DADC"
CYAN = "#669BBC"
VIOLET = "#E63946"
ROSE = "#C1121F"
AMBER = "#FDF0D5"

W = 880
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
@keyframes nudgeup{0%,100%{transform:none}50%{transform:translate(3px,-3px)}}
@keyframes tilein{0%{opacity:0;transform:translateY(30px) scale(.8)}65%{opacity:1;transform:translateY(-3px) scale(1.03)}100%{opacity:1;transform:none}}
.r{opacity:0;animation:rise .75s cubic-bezier(.2,.7,.2,1) both;transform-box:fill-box}
.f{opacity:0;animation:fade .8s ease-out both}
.g{transform-box:fill-box;transform-origin:bottom;transform:scaleY(0);animation:grow .75s cubic-bezier(.2,.7,.2,1) both}
.p{opacity:0;transform-box:fill-box;transform-origin:center;animation:pop .38s ease-out both}
.live{animation:pulse 1.6s ease-in-out infinite}
.nu{transform-box:fill-box;animation:nudgeup 1.8s ease-in-out infinite}
.ti{opacity:0;transform-box:fill-box;transform-origin:50% 60%;animation:tilein .8s cubic-bezier(.2,.8,.2,1) both}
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
    h = 312
    ascii_raw = ASCII_PATH.read_text(encoding="utf-8")
    m = re.search(r"<svg[^>]*>(.*)</svg>", ascii_raw, re.S)
    ascii_inner = m.group(1) if m else ""
    pfp_b64 = base64.b64encode(PFP_PATH.read_bytes()).decode("ascii")
    total = data.get("total", 0)
    longest = data.get("longest_streak", {}).get("length", 0)

    body = f"""
    <defs>
      <linearGradient id="hg" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stop-color="{CYAN}"/>
        <stop offset="100%" stop-color="{VIOLET}"/>
      </linearGradient>
      <clipPath id="hp"><circle cx="72" cy="110" r="38"/></clipPath>
    </defs>
    <rect width="{W}" height="{h}" rx="14" fill="{BG}" stroke="{BORDER}" stroke-width="1.2"/>

    <!-- Top status -->
    <g class="f" style="animation-delay:0.05s">
      <circle cx="36" cy="34" r="4.5" fill="{CYAN}" class="live"/>
      <text x="50" y="38" font-family="{MONO}" font-size="11.5" letter-spacing="1.2" fill="{MUTED}">YOUKNOWME19 · SYSTEMS &amp; AI ENGINEER</text>
    </g>

    <!-- Left PFP + Name -->
    <g class="r" style="animation-delay:0.12s">
      <circle cx="72" cy="110" r="41" fill="none" stroke="url(#hg)" stroke-width="2.5"/>
      <image href="data:image/jpeg;base64,{pfp_b64}" x="34" y="72" width="76" height="76" preserveAspectRatio="xMidYMid slice" clip-path="url(#hp)"/>
      <text x="128" y="108" font-family="{SERIF}" font-size="60" fill="{INK}">Sandeep<tspan font-style="italic" fill="{CYAN}">.</tspan></text>
      <text x="130" y="134" font-family="{MONO}" font-size="12.5" fill="{VIOLET}">@youknowme19 · 52 repositories</text>
    </g>

    <!-- Bio & Pills -->
    <g class="r" style="animation-delay:0.25s">
      <text x="34" y="182" font-family="{SANS}" font-size="15" font-weight="600" fill="{INK_SOFT}">Neuro-Symbolic Security, LLVM Compilers &amp; On-Device AI</text>
      <text x="34" y="206" font-family="{SANS}" font-size="13.5" fill="{MUTED}">Engineering GNN-guided fuzzers (angr + Z3), compiler phase-ordering</text>
      <text x="34" y="226" font-family="{SANS}" font-size="13.5" fill="{MUTED}">doctors, and featherweight offline AI applications.</text>
    </g>

    <g transform="translate(34, 250)"><g class="r" style="animation-delay:0.38s">
      <rect x="0" y="0" width="144" height="32" rx="8" fill="{SURFACE}" stroke="{BORDER}"/>
      <text x="12" y="20" font-family="{MONO}" font-size="11" fill="{CYAN}">⚡ {total} commits/yr</text>

      <rect x="154" y="0" width="154" height="32" rx="8" fill="{SURFACE}" stroke="{BORDER}"/>
      <text x="166" y="20" font-family="{MONO}" font-size="11" fill="{VIOLET}">🔥 {longest}d best streak</text>

      <rect x="318" y="0" width="142" height="32" rx="8" fill="{SURFACE}" stroke="{BORDER}"/>
      <text x="330" y="20" font-family="{MONO}" font-size="11" fill="{AMBER}">LC: sandy191020</text>
    </g></g>

    <!-- Right Terminal ASCII Portrait (1:1 aspect ratio, zero squishing) -->
    <g transform="translate(514, 18)"><g class="r" style="animation-delay:0.2s">
      <rect width="344" height="276" rx="12" fill="#001d2d" stroke="{BORDER}" stroke-width="1.2"/>
      <circle cx="18" cy="15" r="4" fill="#E63946"/>
      <circle cx="32" cy="15" r="4" fill="#FDF0D5"/>
      <circle cx="46" cy="15" r="4" fill="#669BBC"/>
      <text x="172" y="18" text-anchor="middle" font-family="{MONO}" font-size="10.5" fill="{MUTED}">pfp.jpg --ascii</text>
      <line x1="0" y1="28" x2="344" y2="28" stroke="{BORDER}" stroke-width="1"/>
      <g transform="translate(26, 36)">
        {ascii_inner}
      </g>
    </g></g>
    """
    return wrap_svg(W, h, body, ["serif", "serif-i", "sans", "sans-b", "mono"], "Sandeep — Systems & AI Engineer")


def render_projects() -> str:
    w = 434.0
    h = 228
    projs = [
        ("Autotune LLVM Doctor", "AI-guided C/C++ compiler phase-ordering", "Python · LLVM", CYAN),
        ("graph_z3 Fuzzer", "GNN-guided symbolic execution (angr + Z3)", "C · PyTorch · Z3", VIOLET),
        ("On-Device Live STT", "<200MB local speech-to-text desktop app", "Tauri · whisper.cpp", ROSE),
        ("LinkedIn Smart Greet", "Context-aware LLM outreach extension", "TypeScript · React", AMBER),
    ]
    rows = []
    for i, (name, desc, stack, col) in enumerate(projs):
        y = 58 + i * 40
        delay = 0.2 + i * 0.08
        rows.append(
            f'<g transform="translate(24, {y})"><g class="r" style="animation-delay:{delay:.2f}s">'
            f'<rect x="0" y="6" width="4" height="24" rx="2" fill="{col}"/>'
            f'<text x="14" y="16" font-family="{SANS}" font-size="13.5" font-weight="600" fill="{INK}">{escape(name)}</text>'
            f'<text x="386" y="16" text-anchor="end" font-family="{MONO}" font-size="10" fill="{col}">{escape(stack)}</text>'
            f'<text x="14" y="32" font-family="{SANS}" font-size="11.5" fill="{MUTED}">{escape(desc)}</text>'
            f'</g></g>'
        )
    body = f"""
    <rect width="{w:.1f}" height="{h}" rx="14" fill="{BG}" stroke="{BORDER}" stroke-width="1.2"/>
    <text x="24" y="34" font-family="{MONO}" font-size="11.5" letter-spacing="1.2" fill="{MUTED}">FEATURED ENGINEERING</text>
    {''.join(rows)}
    """
    return wrap_svg(w, h, body, ["sans", "sans-b", "mono"], "Featured Engineering Projects", right=6)


def render_activity(data: dict) -> str:
    w = 434.0
    h = 228
    monthly = data.get("monthly", [])[-12:]
    max_c = max([m["count"] for m in monthly] + [1])
    cur_streak = data.get("current_streak", {}).get("length", 0)
    long_streak = data.get("longest_streak", {}).get("length", 0)
    best = data.get("best_day", {})

    bars = []
    bx0, bw, bgap, max_bh, base_y = 26, 20, 11, 78, 138
    for i, m in enumerate(monthly):
        bh = max(5, int((m["count"] / max_c) * max_bh))
        x = bx0 + i * (bw + bgap)
        y = base_y - bh
        col = "#E63946" if m["count"] == max_c else "#457B9D"
        delay = 0.25 + i * 0.04
        bars.append(
            f'<rect class="g" style="animation-delay:{delay:.2f}s" x="{x}" y="{y}" width="{bw}" height="{bh}" rx="4" fill="{col}"/>'
            f'<text x="{x + bw / 2}" y="{base_y + 15}" text-anchor="middle" font-family="{MONO}" font-size="9.5" fill="{MUTED}">{escape(m["label"][0])}</text>'
        )

    body = f"""
    <rect width="{w:.1f}" height="{h}" rx="14" fill="{BG}" stroke="{BORDER}" stroke-width="1.2"/>
    <text x="24" y="34" font-family="{MONO}" font-size="11.5" letter-spacing="1.2" fill="{MUTED}">12-MONTH VELOCITY</text>
    {''.join(bars)}
    <line x1="24" y1="166" x2="{w - 24:.1f}" y2="166" stroke="{BORDER}" stroke-width="1"/>
    <g transform="translate(24, 184)"><g class="r" style="animation-delay:0.45s">
      <text x="0" y="0" font-family="{MONO}" font-size="10" fill="{MUTED}">STREAK</text>
      <text x="0" y="20" font-family="{SANS}" font-size="16" font-weight="600" fill="{INK}">{cur_streak}d</text>

      <text x="110" y="0" font-family="{MONO}" font-size="10" fill="{MUTED}">BEST STREAK</text>
      <text x="110" y="20" font-family="{SANS}" font-size="16" font-weight="600" fill="{CYAN}">{long_streak}d</text>

      <text x="235" y="0" font-family="{MONO}" font-size="10" fill="{MUTED}">BUSIEST DAY</text>
      <text x="235" y="20" font-family="{SANS}" font-size="16" font-weight="600" fill="{VIOLET}">{best.get("count", 0)} commits</text>
    </g></g>
    """
    return wrap_svg(w, h, body, ["sans", "sans-b", "mono"], "Activity & Streaks", left=6)


def render_heatmap(data: dict) -> str:
    h = 186
    days = data.get("days", [])
    total = data.get("total", 0)
    shades = ["#07334b", "#457B9D", "#669BBC", "#A8DADC", "#E63946"]

    start_pad = 0
    if days:
        dt = datetime.datetime.strptime(days[0]["date"], "%Y-%m-%d")
        start_pad = (dt.weekday() + 1) % 7

    cells_svg = []
    cell_sz, gap, ox, oy = 12, 3.2, 32, 58
    for i, d in enumerate(days):
        pos = i + start_pad
        col, row = pos // 7, pos % 7
        if col >= 53:
            continue
        x = ox + col * (cell_sz + gap)
        y = oy + row * (cell_sz + gap)
        lvl = min(4, max(0, int(d.get("level", 0))))
        delay = 0.2 + col * 0.014
        cells_svg.append(
            f'<rect class="p" style="animation-delay:{delay:.3f}s" x="{x:.1f}" y="{y:.1f}" '
            f'width="{cell_sz}" height="{cell_sz}" rx="3" fill="{shades[lvl]}"/>'
        )

    body = f"""
    <rect width="{W}" height="{h}" rx="14" fill="{BG}" stroke="{BORDER}" stroke-width="1.2"/>
    <text x="32" y="34" font-family="{MONO}" font-size="11.5" letter-spacing="1.2" fill="{MUTED}">CONTRIBUTION MATRIX · 365 DAYS</text>
    <text x="{W - 32}" y="34" text-anchor="end" font-family="{SANS}" font-size="14.5" font-weight="600" fill="{CYAN}">{total:,} contributions</text>
    {''.join(cells_svg)}
    """
    return wrap_svg(W, h, body, ["sans-b", "mono"], f"Contribution Heatmap: {total}")


def render_game_card() -> str:
    w = 582.667
    h = 236
    body = f"""
    <defs><clipPath id="sclip"><rect x="22" y="50" width="538.667" height="162" rx="10"/></clipPath></defs>
    <rect width="{w:.3f}" height="{h}" rx="14" fill="{BG}" stroke="{BORDER}" stroke-width="1.2"/>
    <g class="f" style="animation-delay:0.15s">
      <circle cx="32" cy="29" r="4" fill="{ROSE}" class="live"/>
      <text x="44" y="33" font-family="{MONO}" font-size="11.5" letter-spacing="1" fill="{MUTED}">ARCADE · BUG INVADERS (60FPS)</text>
      <text x="542" y="33" text-anchor="end" font-family="{MONO}" font-size="11.5" fill="{CYAN}">PLAY SHOOTER</text>
      <text class="nu" x="548" y="33" font-family="{MONO}" font-size="11.5" fill="{CYAN}">&#8599;</text>
    </g>

    <g clip-path="url(#sclip)">
      <rect x="22" y="50" width="538.667" height="162" rx="10" fill="#001d2d" stroke="{BORDER}" stroke-width="1"/>
      <!-- Stars -->
      <circle cx="80" cy="75" r="1.2" fill="#FDF0D5" opacity="0.7"/><circle cx="210" cy="90" r="1" fill="#A8DADC" opacity="0.7"/>
      <circle cx="340" cy="68" r="1.4" fill="#FDF0D5" opacity="0.7"/><circle cx="480" cy="110" r="1.2" fill="#A8DADC" opacity="0.7"/>
      <circle cx="150" cy="160" r="1" fill="#FDF0D5" opacity="0.7"/><circle cx="410" cy="175" r="1.2" fill="#A8DADC" opacity="0.7"/>

      <!-- Animated Bug Invaders Formation -->
      <g>
        <animateTransform attributeName="transform" type="translate" values="-30,0; 30,0; -30,0" dur="3.6s" repeatCount="indefinite"/>
        <rect x="130" y="72" width="24" height="16" rx="4" fill="{ROSE}"/>
        <rect x="185" y="72" width="24" height="16" rx="4" fill="{VIOLET}"/>
        <rect x="240" y="72" width="24" height="16" rx="4" fill="{CYAN}"/>
        <rect x="295" y="72" width="24" height="16" rx="4" fill="{AMBER}"/>
        <rect x="350" y="72" width="24" height="16" rx="4" fill="{ROSE}"/>
        <rect x="405" y="72" width="24" height="16" rx="4" fill="{VIOLET}"/>

        <rect x="158" y="100" width="24" height="16" rx="4" fill="{CYAN}"/>
        <rect x="213" y="100" width="24" height="16" rx="4" fill="{AMBER}"/>
        <rect x="268" y="100" width="24" height="16" rx="4" fill="{ROSE}"/>
        <rect x="323" y="100" width="24" height="16" rx="4" fill="{VIOLET}"/>
        <rect x="378" y="100" width="24" height="16" rx="4" fill="{CYAN}"/>
      </g>

      <!-- Shooting Laser Beam -->
      <rect x="289" y="140" width="4" height="14" rx="2" fill="{CYAN}">
        <animate attributeName="y" values="175;65" dur="0.85s" repeatCount="indefinite"/>
      </rect>

      <!-- Cyber Ship -->
      <g>
        <animateTransform attributeName="transform" type="translate" values="200,188; 380,188; 200,188" dur="4.2s" repeatCount="indefinite"/>
        <polygon points="0,-14 16,12 5,7 -5,7 -16,12" fill="{CYAN}"/>
      </g>
    </g>
    """
    return wrap_svg(w, h, body, ["mono"], "Play Bug Invaders 60FPS Space Shooter", right=4)


def render_views_card(data: dict) -> str:
    w = 285.333
    h = 236
    views = data.get("profile_views", 128)
    body = f"""
    <rect width="{w:.3f}" height="{h}" rx="14" fill="{BG}" stroke="{BORDER}" stroke-width="1.2"/>
    <text x="24" y="33" font-family="{MONO}" font-size="11.5" letter-spacing="1.2" fill="{MUTED}">PROFILE VIEWS</text>
    <text x="24" y="104" font-family="{SERIF}" font-size="60" fill="{INK}">{views:,}</text>
    <line x1="24" y1="134" x2="{w - 24:.1f}" y2="134" stroke="{BORDER}" stroke-width="1"/>
    <text x="24" y="166" font-family="{MONO}" font-size="11" fill="{MUTED}">PUBLIC REPOS</text>
    <text x="24" y="198" font-family="{SANS}" font-size="24" font-weight="600" fill="{VIOLET}">52 shipped</text>
    """
    return wrap_svg(w, h, body, ["serif", "sans-b", "mono"], "Profile Views & Repos", left=8)


def render_techstack() -> str:
    h = 178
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
    tw, th, gap, ox = 60, 72, 8, 34
    for i, (label, fn) in enumerate(items):
        x = ox + i * (tw + gap)
        y = 62
        icon_path = ICONS_DIR / fn
        icon_inner = ""
        if icon_path.exists():
            raw = icon_path.read_text(encoding="utf-8")
            m = re.search(r"<svg[^>]*viewBox=\"([^\"]+)\"[^>]*>(.*)</svg>", raw, re.S)
            if m:
                vb = m.group(1).split()
                vw = float(vb[2]) if len(vb) >= 3 else 24.0
                sc = 24.0 / vw
                icon_inner = f'<g transform="translate({x + 18:.1f}, {y + 12:.1f}) scale({sc:.4f})" fill="{INK}">{m.group(2)}</g>'
        delay = 0.15 + i * 0.04
        tiles.append(
            f'<g class="ti" style="animation-delay:{delay:.3f}s">'
            f'<rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="10" fill="{SURFACE}" stroke="{BORDER}" stroke-width="1"/>'
            f'{icon_inner}'
            f'<text x="{x + tw / 2}" y="{y + 56}" text-anchor="middle" font-family="{MONO}" font-size="8.2" fill="{INK_SOFT}">{escape(label)}</text>'
            f'</g>'
        )

    body = f"""
    <rect width="{W}" height="{h}" rx="14" fill="{BG}" stroke="{BORDER}" stroke-width="1.2"/>
    <text x="34" y="34" font-family="{MONO}" font-size="11.5" letter-spacing="1.2" fill="{MUTED}">TECH ARSENAL</text>
    <text x="{W - 34}" y="34" text-anchor="end" font-family="{MONO}" font-size="11.5" fill="{CYAN}">C++ · LLVM · PyTorch · Z3 · angr</text>
    {''.join(tiles)}
    """
    return wrap_svg(W, h, body, ["mono"], "Tech Arsenal", bottom=0)


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "hero.svg").write_text(render_hero(data), encoding="utf-8")
    (OUT_DIR / "projects.svg").write_text(render_projects(), encoding="utf-8")
    (OUT_DIR / "activity.svg").write_text(render_activity(data), encoding="utf-8")
    (OUT_DIR / "heatmap.svg").write_text(render_heatmap(data), encoding="utf-8")
    (OUT_DIR / "game.svg").write_text(render_game_card(), encoding="utf-8")
    (OUT_DIR / "views.svg").write_text(render_views_card(data), encoding="utf-8")
    (OUT_DIR / "techstack.svg").write_text(render_techstack(), encoding="utf-8")
    print("Rendered all 7 Dark Obsidian bento cards into cards/")


if __name__ == "__main__":
    main()
