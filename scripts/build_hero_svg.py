#!/usr/bin/env python3
"""Generates assets/hero-card.svg with the user's embedded base64 PFP."""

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
    <linearGradient id="hero-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#05060a"/>
      <stop offset="55%" stop-color="#090b12"/>
      <stop offset="100%" stop-color="#040508"/>
    </linearGradient>

    <radialGradient id="glow-left" cx="16%" cy="50%" r="42%">
      <stop offset="0%" stop-color="#22d3ee" stop-opacity="0.16"/>
      <stop offset="55%" stop-color="#6366f1" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
    </radialGradient>

    <radialGradient id="glow-right" cx="85%" cy="22%" r="48%">
      <stop offset="0%" stop-color="#6366f1" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
    </radialGradient>

    <linearGradient id="ring-grad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#22d3ee"/>
      <stop offset="50%" stop-color="#6366f1"/>
      <stop offset="100%" stop-color="#a855f7"/>
    </linearGradient>

    <linearGradient id="bottom-bar" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#22d3ee" stop-opacity="0"/>
      <stop offset="30%" stop-color="#22d3ee" stop-opacity="0.65"/>
      <stop offset="70%" stop-color="#6366f1" stop-opacity="0.65"/>
      <stop offset="100%" stop-color="#6366f1" stop-opacity="0"/>
    </linearGradient>

    <pattern id="bp-grid" width="36" height="36" patternUnits="userSpaceOnUse">
      <path d="M 36 0 L 0 0 0 36" fill="none" stroke="#ffffff" stroke-opacity="0.022" stroke-width="0.8"/>
      <circle cx="36" cy="36" r="0.8" fill="#ffffff" fill-opacity="0.05"/>
    </pattern>

    <clipPath id="pfp-clip">
      <circle cx="165" cy="162" r="88"/>
    </clipPath>

    <filter id="neon-blur" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="4" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>

  <style>
    .cmd { font-family: 'SFMono-Regular', Consolas, Menlo, monospace; font-size: 13px; fill: #22d3ee; letter-spacing: 0.06em; }
    .name { font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Inter', 'Segoe UI', sans-serif; font-size: 58px; font-weight: 800; fill: #ffffff; letter-spacing: 0.14em; }
    .role { font-family: 'SFMono-Regular', Consolas, Menlo, monospace; font-size: 13.5px; font-weight: 600; fill: #a1a1aa; letter-spacing: 0.18em; }
    .bio { font-family: -apple-system, BlinkMacSystemFont, 'Inter', 'Segoe UI', sans-serif; font-size: 15px; fill: #d4d4d8; }
    .card-k { font-family: 'SFMono-Regular', Consolas, Menlo, monospace; font-size: 10px; fill: #71717a; letter-spacing: 0.14em; }
    .card-v { font-family: -apple-system, BlinkMacSystemFont, 'Inter', 'Segoe UI', sans-serif; font-size: 13px; font-weight: 600; fill: #f4f4f5; }
    .status-txt { font-family: 'SFMono-Regular', Consolas, Menlo, monospace; font-size: 10.5px; font-weight: 600; fill: #a1a1aa; letter-spacing: 0.1em; }
    .micro { font-family: 'SFMono-Regular', Consolas, Menlo, monospace; font-size: 9.5px; fill: #52525b; letter-spacing: 0.12em; }
  </style>

  <!-- Base Layers -->
  <rect width="1200" height="360" rx="16" fill="url(#hero-bg)"/>
  <rect width="1200" height="360" rx="16" fill="url(#glow-left)"/>
  <rect width="1200" height="360" rx="16" fill="url(#glow-right)"/>
  <rect width="1200" height="360" rx="16" fill="url(#bp-grid)"/>
  <rect x="1" y="1" width="1198" height="358" rx="15" fill="none" stroke="#ffffff" stroke-opacity="0.07" stroke-width="1.2"/>

  <!-- Bottom Accent Beam -->
  <line x1="120" y1="358.5" x2="1080" y2="358.5" stroke="url(#bottom-bar)" stroke-width="2"/>

  <!-- Corner Tactical Markers -->
  <g opacity="0.55">
    <path d="M 22 28 L 22 18 L 32 18" fill="none" stroke="#22d3ee" stroke-width="1.2"/>
    <path d="M 1178 28 L 1178 18 L 1168 18" fill="none" stroke="#6366f1" stroke-width="1.2"/>
    <path d="M 22 332 L 22 342 L 32 342" fill="none" stroke="#6366f1" stroke-width="1.2"/>
    <path d="M 1178 332 L 1178 342 L 1168 342" fill="none" stroke="#22d3ee" stroke-width="1.2"/>
    <text x="42" y="25" class="micro">NOIR // SYS.019</text>
    <text x="1030" y="25" class="micro">GITHUB // @YOUKNOWME19</text>
  </g>

  <!-- PFP Frame & Embedded Avatar -->
  <g>
    <!-- Outer Rotating Cyber Ring -->
    <circle cx="165" cy="162" r="102" fill="none" stroke="url(#ring-grad)" stroke-width="1.5" stroke-dasharray="18 10 4 10" opacity="0.75">
      <animateTransform attributeName="transform" type="rotate" from="0 165 162" to="360 165 162" dur="24s" repeatCount="indefinite"/>
    </circle>
    <!-- Inner Solid Glow Ring -->
    <circle cx="165" cy="162" r="92" fill="#090b12" stroke="url(#ring-grad)" stroke-width="2.5" filter="url(#neon-blur)"/>
    <!-- Real GitHub PFP -->
    <image href="data:image/jpeg;base64,__B64__" x="77" y="74" width="176" height="176" preserveAspectRatio="xMidYMid slice" clip-path="url(#pfp-clip)"/>
    <!-- Subtle inner vignette border -->
    <circle cx="165" cy="162" r="88" fill="none" stroke="#ffffff" stroke-opacity="0.12" stroke-width="1"/>
  </g>

  <!-- Online Status Pill under PFP -->
  <g transform="translate(65, 282)">
    <rect width="200" height="28" rx="14" fill="#0f111a" stroke="#27272a" stroke-width="1"/>
    <circle cx="18" cy="14" r="4" fill="#10b981" filter="url(#neon-blur)">
      <animate attributeName="opacity" values="1;0.35;1" dur="2s" repeatCount="indefinite"/>
    </circle>
    <text x="30" y="18" class="status-txt">ONLINE // SHIPPING</text>
  </g>

  <!-- Right Side Identity & Telemetry -->
  <g transform="translate(320, 68)">
    <!-- Terminal Prompt -->
    <text x="0" y="0" class="cmd">~/youknowme19 $ whoami --noir</text>
    <rect x="262" y="-12" width="8" height="15" fill="#22d3ee">
      <animate attributeName="opacity" values="1;0;1" dur="1.1s" repeatCount="indefinite"/>
    </rect>

    <!-- Main Name -->
    <text x="-2" y="64" class="name">SANDEEP</text>

    <!-- Role Line -->
    <text x="2" y="96" class="role">AI SYSTEMS  •  PROGRAM ANALYSIS  •  FULL-STACK</text>

    <!-- Short Punchy Bio -->
    <text x="2" y="132" class="bio">Engineering neuro-symbolic fuzzers, compiler optimizers, and on-device AI apps.</text>

    <!-- 3 Telemetry Cards -->
    <g transform="translate(0, 162)">
      <rect x="0" y="0" width="250" height="66" rx="10" fill="#0d0f17" stroke="#27272a" stroke-width="1"/>
      <text x="16" y="23" class="card-k">RESEARCH &amp; AI</text>
      <text x="16" y="46" class="card-v">GNNs • Z3 • angr • LLVM</text>

      <rect x="268" y="0" width="250" height="66" rx="10" fill="#0d0f17" stroke="#27272a" stroke-width="1"/>
      <text x="284" y="23" class="card-k">CORE STACK</text>
      <text x="284" y="46" class="card-v">Python • C++ • TypeScript</text>

      <rect x="536" y="0" width="250" height="66" rx="10" fill="#0d0f17" stroke="#27272a" stroke-width="1"/>
      <text x="552" y="23" class="card-k">COMPETITIVE</text>
      <text x="552" y="46" class="card-v">43+ Repos • LC: sandy191020</text>
    </g>
  </g>

  <!-- Subtle Right Corner Graph Decoration -->
  <g transform="translate(1030, 56)" opacity="0.35">
    <line x1="20" y1="20" x2="75" y2="5" stroke="#6366f1" stroke-width="1"/>
    <line x1="75" y1="5" x2="115" y2="42" stroke="#22d3ee" stroke-width="1"/>
    <line x1="20" y1="20" x2="60" y2="62" stroke="#6366f1" stroke-width="1"/>
    <line x1="60" y1="62" x2="115" y2="42" stroke="#22d3ee" stroke-width="1"/>
    <circle cx="20" cy="20" r="3" fill="#22d3ee"/>
    <circle cx="75" cy="5" r="3" fill="#6366f1"/>
    <circle cx="115" cy="42" r="3.5" fill="#22d3ee"/>
    <circle cx="60" cy="62" r="3" fill="#a855f7"/>
  </g>
</svg>
'''
    svg = svg.replace("__B64__", b64)
    OUT_PATH.write_text(svg, encoding="utf-8")
    print(f"Wrote {OUT_PATH} ({len(svg)} bytes)")


if __name__ == "__main__":
    main()
