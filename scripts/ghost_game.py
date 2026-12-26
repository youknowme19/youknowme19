#!/usr/bin/env python3
"""
Ghost Protocol — Live GitHub Profile README Arcade Game Engine.
Reads/updates assets/game_state.json and renders assets/ghost-game.svg.
"""

from __future__ import annotations

import argparse
import html
import json
import os
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE_PATH = ROOT / "assets" / "game_state.json"
SVG_PATH = ROOT / "assets" / "ghost-game.svg"

# 15 cols x 9 rows classic cyber-maze
INITIAL_MAZE = [
    "###############",
    "#O....#.#....O#",
    "#.##..#.#..##.#",
    "#.............#",
    "#.##.#...#.##.#",
    "#....#...#....#",
    "#.##..###..##.#",
    "#O...........O#",
    "###############",
]

PLAYER_SPAWN = [7, 7]
GHOST_SPAWNS = [
    {"name": "BLINKY", "color": "#ef4444", "pos": [4, 7], "home": [4, 7], "dir": "LEFT"},
    {"name": "INKY", "color": "#22d3ee", "pos": [4, 6], "home": [4, 6], "dir": "UP"},
    {"name": "PHANTOM", "color": "#a855f7", "pos": [4, 8], "home": [4, 8], "dir": "RIGHT"},
]

DIRS = {
    "UP": (-1, 0),
    "DOWN": (1, 0),
    "LEFT": (0, -1),
    "RIGHT": (0, 1),
}


def fresh_state(high_score: int = 0, level: int = 1, score: int = 0, lives: int = 3, player_name: str = "youknowme19") -> dict:
    board = list(INITIAL_MAZE)
    # Clear spawn tiles of pellets
    pr, pc = PLAYER_SPAWN
    row = list(board[pr])
    row[pc] = " "
    board[pr] = "".join(row)
    for g in GHOST_SPAWNS:
        gr, gc = g["pos"]
        grow = list(board[gr])
        if grow[gc] in (".", "O"):
            grow[gc] = " "
            board[gr] = "".join(grow)

    return {
        "board": board,
        "player": list(PLAYER_SPAWN),
        "player_dir": "RIGHT",
        "ghosts": [dict(g, pos=list(g["pos"]), home=list(g["home"])) for g in GHOST_SPAWNS],
        "score": score,
        "high_score": max(high_score, score),
        "lives": lives,
        "level": level,
        "power_turns": 0,
        "moves": 0,
        "last_player": player_name,
        "last_event": f"Level {level} initialized — pick a direction below to play!",
        "status": "PLAYING",
    }


def load_state() -> dict:
    if STATE_PATH.exists():
        try:
            return json.loads(STATE_PATH.read_text(encoding="utf-8"))
        except Exception:
            pass
    return fresh_state()


def save_state(state: dict) -> None:
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    STATE_PATH.write_text(json.dumps(state, indent=2), encoding="utf-8")


def is_walkable(board: list[str], r: int, c: int) -> bool:
    if 0 <= r < len(board) and 0 <= c < len(board[0]):
        return board[r][c] != "#"
    return False


def count_pellets(board: list[str]) -> int:
    return sum(row.count(".") + row.count("O") for row in board)


def valid_moves(board: list[str], pos: list[int]) -> list[tuple[str, list[int]]]:
    res = []
    for dname, (dr, dc) in DIRS.items():
        nr, nc = pos[0] + dr, pos[1] + dc
        if is_walkable(board, nr, nc):
            res.append((dname, [nr, nc]))
    return res


def move_ghosts(state: dict) -> list[str]:
    events = []
    board = state["board"]
    pr, pc = state["player"]
    frightened = state["power_turns"] > 0

    for idx, g in enumerate(state["ghosts"]):
        options = valid_moves(board, g["pos"])
        if not options:
            continue

        if frightened:
            # Flee: maximize Manhattan distance from player
            options.sort(key=lambda item: abs(item[1][0] - pr) + abs(item[1][1] - pc), reverse=True)
            chosen_dir, chosen_pos = options[0]
        elif idx == 0:
            # BLINKY: greedy chase with slight tie-break randomness
            options.sort(key=lambda item: abs(item[1][0] - pr) + abs(item[1][1] - pc) + random.uniform(0, 0.4))
            chosen_dir, chosen_pos = options[0]
        elif idx == 1:
            # INKY: target 2 tiles ahead of player
            dr, dc = DIRS.get(state["player_dir"], (0, 1))
            tr, tc = pr + dr * 2, pc + dc * 2
            options.sort(key=lambda item: abs(item[1][0] - tr) + abs(item[1][1] - tc) + random.uniform(0, 0.8))
            chosen_dir, chosen_pos = options[0]
        else:
            # PHANTOM: erratic patrol, 50% chase, 50% random
            if random.random() < 0.5:
                options.sort(key=lambda item: abs(item[1][0] - pr) + abs(item[1][1] - pc))
                chosen_dir, chosen_pos = options[0]
            else:
                chosen_dir, chosen_pos = random.choice(options)

        g["dir"] = chosen_dir
        g["pos"] = chosen_pos

    return events


def check_collisions(state: dict) -> str | None:
    pr, pc = state["player"]
    frightened = state["power_turns"] > 0
    for g in state["ghosts"]:
        if g["pos"] == [pr, pc]:
            if frightened:
                state["score"] += 200
                state["high_score"] = max(state["high_score"], state["score"])
                g["pos"] = list(g["home"])
                return f"Ate {g['name']} (+200 PTS)!"
            else:
                state["lives"] -= 1
                if state["lives"] <= 0:
                    state["status"] = "GAME_OVER"
                    return f"Caught by {g['name']}! GAME OVER — Final Score: {state['score']}."
                # Reset positions
                state["player"] = list(PLAYER_SPAWN)
                for gg in state["ghosts"]:
                    gg["pos"] = list(gg["home"])
                return f"Caught by {g['name']}! -1 Life ({state['lives']} left)."
    return None


def step_game(state: dict, action: str, player_name: str) -> dict:
    if action == "RESET" or state.get("status") == "GAME_OVER" and action == "RESET":
        return fresh_state(high_score=state.get("high_score", 0), player_name=player_name)

    if state.get("status") == "GAME_OVER":
        state["last_player"] = player_name
        state["last_event"] = "Game Over! Click NEW GAME below to start a fresh run."
        return state

    if action not in DIRS:
        return state

    board = state["board"]
    dr, dc = DIRS[action]
    nr, nc = state["player"][0] + dr, state["player"][1] + dc
    state["player_dir"] = action
    state["last_player"] = player_name
    state["moves"] += 1

    notes = []
    if is_walkable(board, nr, nc):
        state["player"] = [nr, nc]
        tile = board[nr][nc]
        if tile == ".":
            row = list(board[nr])
            row[nc] = " "
            board[nr] = "".join(row)
            state["score"] += 10
            notes.append("+10 DATA")
        elif tile == "O":
            row = list(board[nr])
            row[nc] = " "
            board[nr] = "".join(row)
            state["score"] += 50
            state["power_turns"] = 9
            notes.append("POWER CORE! +50 PTS (HUNT MODE!)")
        else:
            notes.append(f"Moved {action}")
    else:
        notes.append(f"Blocked by wall ({action})")

    state["high_score"] = max(state["high_score"], state["score"])

    # Check collision after player move
    col1 = check_collisions(state)
    if col1:
        notes.append(col1)

    # Move ghosts if still playing
    if state["status"] == "PLAYING":
        move_ghosts(state)
        col2 = check_collisions(state)
        if col2:
            notes.append(col2)

    if state["power_turns"] > 0:
        state["power_turns"] -= 1

    # Level clear check
    remaining = count_pellets(board)
    if remaining == 0 and state["status"] == "PLAYING":
        next_lvl = state["level"] + 1
        bonus = 300
        new_score = state["score"] + bonus
        new_state = fresh_state(
            high_score=max(state["high_score"], new_score),
            level=next_lvl,
            score=new_score,
            lives=state["lives"],
            player_name=player_name,
        )
        new_state["moves"] = state["moves"]
        new_state["last_event"] = f"@{player_name} cleared Level {state['level']}! (+{bonus} BONUS)"
        return new_state

    state["last_event"] = f"@{player_name}: " + " • ".join(notes) + f" ({remaining} pellets left)"
    return state


def render_svg(state: dict) -> str:
    board = state["board"]
    rows = len(board)
    cols = len(board[0])
    cell = 48
    pad_x = 42
    hud_h = 74
    footer_h = 54
    width = pad_x * 2 + cols * cell  # 84 + 720 = 804
    height = hud_h + rows * cell + footer_h  # 74 + 432 + 54 = 560

    frightened = state.get("power_turns", 0) > 0
    last_player = html.escape(str(state.get("last_player", "youknowme19")))
    last_event = html.escape(str(state.get("last_event", "")))
    if len(last_event) > 78:
        last_event = last_event[:75] + "..."

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" height="100%">',
        """  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#05060b"/>
      <stop offset="100%" stop-color="#0a0c14"/>
    </linearGradient>
    <linearGradient id="wallGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#1e1b4b"/>
      <stop offset="100%" stop-color="#312e81"/>
    </linearGradient>
    <filter id="glow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="2.5" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M 24 0 L 0 0 0 24" fill="none" stroke="#ffffff" stroke-opacity="0.02" stroke-width="1"/>
    </pattern>
  </defs>
  <style>
    .hud-title { font-family: 'SFMono-Regular', Consolas, Menlo, monospace; font-size: 13px; font-weight: 700; fill: #e4e4e7; letter-spacing: 0.14em; }
    .hud-label { font-family: 'SFMono-Regular', Consolas, Menlo, monospace; font-size: 10px; fill: #71717a; letter-spacing: 0.12em; }
    .hud-val { font-family: 'SFMono-Regular', Consolas, Menlo, monospace; font-size: 16px; font-weight: 700; fill: #22d3ee; }
    .hud-hi { font-family: 'SFMono-Regular', Consolas, Menlo, monospace; font-size: 16px; font-weight: 700; fill: #facc15; }
    .footer-txt { font-family: 'SFMono-Regular', Consolas, Menlo, monospace; font-size: 12px; fill: #a1a1aa; }
    .badge-txt { font-family: 'SFMono-Regular', Consolas, Menlo, monospace; font-size: 10px; font-weight: 700; fill: #05060b; }
  </style>""",
        f'  <rect width="{width}" height="{height}" rx="14" fill="url(#bg)" stroke="#27272a" stroke-width="1.5"/>',
        f'  <rect width="{width}" height="{height}" rx="14" fill="url(#grid)"/>',
        # HUD Header
        f'  <circle cx="32" cy="30" r="5" fill="#22d3ee" filter="url(#glow)">'
        f'<animate attributeName="opacity" values="1;0.3;1" dur="1.8s" repeatCount="indefinite"/></circle>',
        f'  <text x="46" y="34" class="hud-title">GHOST PROTOCOL // LIVE ARCADE</text>',
        f'  <text x="46" y="52" class="hud-label">LAST MOVE BY @{last_player} • MOVES: {state.get("moves", 0)}</text>',
        # Stats right side
        f'  <text x="470" y="25" class="hud-label">SCORE</text>',
        f'  <text x="470" y="47" class="hud-val">{state["score"]:04d}</text>',
        f'  <text x="555" y="25" class="hud-label">HIGH</text>',
        f'  <text x="555" y="47" class="hud-hi">{state["high_score"]:04d}</text>',
        f'  <text x="640" y="25" class="hud-label">LVL</text>',
        f'  <text x="640" y="47" class="hud-val">{state["level"]:02d}</text>',
        f'  <text x="705" y="25" class="hud-label">LIVES</text>',
    ]

    # Lives hearts/icons
    for i in range(3):
        lx = 708 + i * 20
        fill = "#facc15" if i < state["lives"] else "#27272a"
        parts.append(f'  <circle cx="{lx}" cy="41" r="6" fill="{fill}"/>')

    # Hunt mode pill if active
    if frightened:
        parts.append(f'  <rect x="332" y="18" width="118" height="22" rx="11" fill="#22d3ee" filter="url(#glow)"/>')
        parts.append(f'  <text x="344" y="33" class="badge-txt">HUNT MODE: {state["power_turns"]}T</text>')

    # Maze Divider
    parts.append(f'  <line x1="24" y1="{hud_h - 6}" x2="{width - 24}" y2="{hud_h - 6}" stroke="#27272a" stroke-width="1"/>')

    # Render Maze Tiles
    for r in range(rows):
        for c in range(cols):
            x = pad_x + c * cell
            y = hud_h + r * cell
            cx = x + cell / 2
            cy = y + cell / 2
            ch = board[r][c]
            if ch == "#":
                parts.append(
                    f'  <rect x="{x + 3}" y="{y + 3}" width="{cell - 6}" height="{cell - 6}" '
                    f'rx="8" fill="url(#wallGrad)" stroke="#6366f1" stroke-opacity="0.65" stroke-width="1.5"/>'
                )
            elif ch == ".":
                parts.append(f'  <circle cx="{cx}" cy="{cy}" r="3.5" fill="#e4e4e7" fill-opacity="0.85"/>')
            elif ch == "O":
                parts.append(
                    f'  <circle cx="{cx}" cy="{cy}" r="8" fill="#22d3ee" filter="url(#glow)">'
                    f'<animate attributeName="r" values="6.5;9.5;6.5" dur="1.4s" repeatCount="indefinite"/></circle>'
                )

    # Render Player (Pac-Detective Node)
    pr, pc = state["player"]
    px = pad_x + pc * cell + cell / 2
    py = hud_h + pr * cell + cell / 2
    rot = {"RIGHT": 0, "DOWN": 90, "LEFT": 180, "UP": 270}.get(state.get("player_dir", "RIGHT"), 0)
    parts.append(
        f'  <g transform="translate({px},{py}) rotate({rot})" filter="url(#glow)">'
        f'<path d="M 0 0 L 14 -10 A 16 16 0 1 0 14 10 Z" fill="#facc15"/>'
        f'<circle cx="2" cy="-7" r="2.2" fill="#05060b"/>'
        f'</g>'
    )

    # Render Ghosts
    for idx, g in enumerate(state["ghosts"]):
        gr, gc = g["pos"]
        gx = pad_x + gc * cell + cell / 2
        gy = hud_h + gr * cell + cell / 2
        gcol = "#38bdf8" if frightened else g["color"]
        eye_dx, eye_dy = {"LEFT": (-2, 0), "RIGHT": (2, 0), "UP": (0, -2), "DOWN": (0, 2)}.get(g.get("dir", "LEFT"), (0, 0))
        bob_dur = f"{1.6 + idx * 0.2:.1f}s"
        parts.append(
            f'  <g transform="translate({gx},{gy})" filter="url(#glow)">'
            f'<animateTransform attributeName="transform" type="translate" '
            f'values="{gx},{gy - 2}; {gx},{gy + 2}; {gx},{gy - 2}" dur="{bob_dur}" repeatCount="indefinite"/>'
            f'<path d="M -14 12 L -14 -3 A 14 14 0 0 1 14 -3 L 14 12 L 9 7 L 4 12 L 0 7 L -4 12 L -9 7 Z" fill="{gcol}"/>'
            f'<circle cx="-5" cy="-3" r="4" fill="#ffffff"/>'
            f'<circle cx="5" cy="-3" r="4" fill="#ffffff"/>'
            f'<circle cx="{-5 + eye_dx}" cy="{-3 + eye_dy}" r="2" fill="#09090b"/>'
            f'<circle cx="{5 + eye_dx}" cy="{-3 + eye_dy}" r="2" fill="#09090b"/>'
            f'</g>'
        )

    # Game Over Overlay
    if state.get("status") == "GAME_OVER":
        parts.append(f'  <rect x="192" y="210" width="420" height="130" rx="14" fill="#09090b" fill-opacity="0.92" stroke="#ef4444" stroke-width="2"/>')
        parts.append(f'  <text x="402" y="260" text-anchor="middle" font-family="monospace" font-size="28" font-weight="800" fill="#ef4444">GAME OVER</text>')
        parts.append(f'  <text x="402" y="292" text-anchor="middle" font-family="monospace" font-size="14" fill="#e4e4e7">FINAL SCORE: {state["score"]} • HIGH SCORE: {state["high_score"]}</text>')
        parts.append(f'  <text x="402" y="318" text-anchor="middle" font-family="monospace" font-size="12" fill="#22d3ee">Click NEW GAME below to restart</text>')

    # Footer Ticker
    fy = hud_h + rows * cell + 32
    parts.append(f'  <line x1="24" y1="{hud_h + rows * cell + 6}" x2="{width - 24}" y2="{hud_h + rows * cell + 6}" stroke="#27272a" stroke-width="1"/>')
    parts.append(f'  <text x="32" y="{fy}" class="footer-txt">&gt; {last_event}</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def main() -> None:
    parser = argparse.ArgumentParser(description="Ghost Protocol README Game Engine")
    parser.add_argument("--action", default="RENDER", choices=["UP", "DOWN", "LEFT", "RIGHT", "RESET", "RENDER"])
    parser.add_argument("--player", default="youknowme19")
    args = parser.parse_args()

    state = load_state()
    if args.action != "RENDER":
        state = step_game(state, args.action, args.player)
        save_state(state)
    elif not STATE_PATH.exists():
        save_state(state)

    svg = render_svg(state)
    SVG_PATH.parent.mkdir(parents=True, exist_ok=True)
    SVG_PATH.write_text(svg, encoding="utf-8")
    print(f"Status: {state['status']} | Score: {state['score']} | Event: {state['last_event']}")


if __name__ == "__main__":
    main()
