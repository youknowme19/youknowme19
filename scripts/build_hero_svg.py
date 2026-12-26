#!/usr/bin/env python3
"""Generates a vibrant, MetaMask-style low-poly animated Hero SVG with embedded PFP."""

from __future__ import annotations

import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PFP_PATH = ROOT / "assets" / "pfp.jpg"
OUT_PATH = ROOT / "assets" / "hero-card.svg"


def main() -> None:
    b64 = base64.b64encode(PFP_PATH.read_bytes()).decode("ascii")
    svg = '''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1200 360" width="100%" height="100%">
  <defs>
    <linearGradient id="bg-grad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#070815"/>
      <stop offset="50%" stop-color="#0d1025"/>
      <stop offset="100%" stop-color="#130a24"/>
    </linearGradient>

    <linearGradient id="title-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#22d3ee"/>
      <stop offset="50%" stop-color="#818cf8"/>
      <stop offset="100%" stop-color="#f43f5e"/>
    </linearGradient>

    <linearGradient id="ring-grad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#22d3ee"/>
      <stop offset="50%" stop-color="#a855f7"/>
      <stop offset="100%" stop-color="#f43f5e"/>
    </linearGradient>

    <radialGradient id="aura" cx="16%" cy="50%" r="42%">
      <stop offset="0%" stop-color="#22d3ee" stop-opacity="0.28"/>
      <stop offset="50%" stop-color="#a855f7" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
    </radialGradient>

    <clipPath id="pfp-clip">
      <circle cx="165" cy="175" r="90"/>
    </clipPath>

    <filter id="glow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="5" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>

  <style>
    .cmd { font-family: 'SFMono-Regular', Consolas, Menlo, monospace; font-size: 14px; font-weight: 600; fill: #22d3ee; letter-spacing: 0.06em; }
    .name { font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Inter', sans-serif; font-size: 64px; font-weight: 900; fill: url(#title-grad); letter-spacing: 0.12em; }
    .sub { font-family: 'SFMono-Regular', Consolas, Menlo, monospace; font-size: 14px; font-weight: 700; fill: #e2e8f0; letter-spacing: 0.16em; }
    .bio { font-family: -apple-system, BlinkMacSystemFont, 'Inter', sans-serif; font-size: 15.5px; fill: #cbd5e1; }
    .tag { font-family: 'SFMono-Regular', Consolas, Menlo, monospace; font-size: 11.5px; font-weight: 700; fill: #f8fafc; }
    .poly { stroke: rgba(255,255,255,0.22); stroke-width: 1; }
  </style>

  <!-- Background -->
  <rect width="1200" height="360" rx="18" fill="url(#bg-grad)"/>
  <rect width="1200" height="360" rx="18" fill="url(#aura)"/>
  <rect x="1.5" y="1.5" width="1197" height="357" rx="17" fill="none" stroke="url(#ring-grad)" stroke-opacity="0.45" stroke-width="1.5"/>

  <!-- Vibrant MetaMask-Style Low-Poly Geometric Fox/Mask Mesh on Right -->
  <g transform="translate(880, 32)" opacity="0.92">
    <animateTransform attributeName="transform" type="translate" values="880,32; 880,24; 880,32" dur="5s" repeatCount="indefinite"/>
    <!-- Left Ear -->
    <polygon points="45,20 95,85 25,105" fill="#f43f5e" class="poly"/>
    <polygon points="45,20 120,65 95,85" fill="#e11d48" class="poly"/>
    <!-- Right Ear -->
    <polygon points="245,20 195,85 265,105" fill="#f43f5e" class="poly"/>
    <polygon points="245,20 170,65 195,85" fill="#e11d48" class="poly"/>
    <!-- Crown & Forehead -->
    <polygon points="95,85 145,55 120,65" fill="#a855f7" class="poly"/>
    <polygon points="195,85 145,55 170,65" fill="#9333ea" class="poly"/>
    <polygon points="95,85 145,125 145,55" fill="#6366f1" class="poly"/>
    <polygon points="195,85 145,125 145,55" fill="#4f46e5" class="poly"/>
    <!-- Cheeks -->
    <polygon points="25,105 95,85 65,165" fill="#fb7185" class="poly"/>
    <polygon points="265,105 195,85 225,165" fill="#fb7185" class="poly"/>
    <polygon points="95,85 145,125 65,165" fill="#818cf8" class="poly"/>
    <polygon points="195,85 145,125 225,165" fill="#6366f1" class="poly"/>
    <!-- Muzzle & Snout -->
    <polygon points="65,165 145,125 145,205" fill="#22d3ee" class="poly">
      <animate attributeName="fill-opacity" values="1;0.78;1" dur="3.2s" repeatCount="indefinite"/>
    </polygon>
    <polygon points="225,165 145,125 145,205" fill="#06b6d4" class="poly"/>
    <polygon points="65,165 145,205 105,245" fill="#38bdf8" class="poly"/>
    <polygon points="225,165 145,205 185,245" fill="#0284c7" class="poly"/>
    <polygon points="105,245 145,205 145,265" fill="#facc15" class="poly"/>
    <polygon points="185,245 145,205 145,265" fill="#eab308" class="poly"/>
    <!-- Glowing Eyes -->
    <polygon points="88,128 118,136 98,148" fill="#ffffff" filter="url(#glow)"/>
    <polygon points="202,128 172,136 192,148" fill="#ffffff" filter="url(#glow)"/>
  </g>

  <!-- Animated PFP with Neon Rotating Rings -->
  <g>
    <circle cx="165" cy="175" r="106" fill="none" stroke="url(#ring-grad)" stroke-width="2" stroke-dasharray="22 10 6 10">
      <animateTransform attributeName="transform" type="rotate" from="0 165 175" to="360 165 175" dur="16s" repeatCount="indefinite"/>
    </circle>
    <circle cx="165" cy="175" r="95" fill="none" stroke="#22d3ee" stroke-width="3" filter="url(#glow)"/>
    <image href="data:image/jpeg;base64,__B64__" x="75" y="85" width="180" height="180" preserveAspectRatio="xMidYMid slice" clip-path="url(#pfp-clip)"/>
  </g>

  <!-- Identity & Vibrant Tags -->
  <g transform="translate(310, 74)">
    <text x="0" y="0" class="cmd">~/youknowme19 $ ./launch_profile.sh --mode=vibrant</text>
    <rect x="445" y="-13" width="9" height="16" fill="#f43f5e">
      <animate attributeName="opacity" values="1;0;1" dur="0.9s" repeatCount="indefinite"/>
    </rect>

    <text x="-2" y="72" class="name" filter="url(#glow)">SANDEEP</text>
    <text x="2" y="108" class="sub">AI SYSTEMS  •  LLVM COMPILERS  •  NEURO-SYMBOLIC SECURITY</text>
    <text x="2" y="142" class="bio">Building high-speed developer tools, GNN fuzzers &amp; on-device AI apps.</text>

    <!-- Vibrant Gradient Pills -->
    <g transform="translate(0, 174)">
      <rect x="0" y="0" width="168" height="34" rx="17" fill="#1e1b4b" stroke="#22d3ee" stroke-width="1.5"/>
      <text x="20" y="21" class="tag">⚡ 43+ REPOSITORIES</text>

      <rect x="182" y="0" width="186" height="34" rx="17" fill="#1e1b4b" stroke="#a855f7" stroke-width="1.5"/>
      <text x="202" y="21" class="tag">🧠 GNN + ANGR + Z3</text>

      <rect x="382" y="0" width="184" height="34" rx="17" fill="#1e1b4b" stroke="#f43f5e" stroke-width="1.5"/>
      <text x="402" y="21" class="tag">🕹️ 60FPS ARCADE LIVE</text>
    </g>
  </g>
</svg>
'''
    svg = svg.replace("__B64__", b64)
    OUT_PATH.write_text(svg, encoding="utf-8")
    print(f"Wrote {OUT_PATH} ({len(svg)} bytes)")


if __name__ == "__main__":
    main()
