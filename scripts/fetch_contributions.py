#!/usr/bin/env python3
"""
Scrape real daily contribution counts from GitHub's public contributions endpoint
and write data/contributions.json (no external dependencies required).
"""

from __future__ import annotations

import datetime
import json
import os
import re
import sys
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

USERNAME = os.environ.get("GH_PROFILE_USER", "youknowme19")
URL = f"https://github.com/users/{USERNAME}/contributions"
ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT / "data" / "contributions.json"


class ContribParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.cells: dict[str, dict] = {}
        self.tooltips: dict[str, str] = {}
        self._cur_tooltip_for: str | None = None
        self._cur_tooltip_buf: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        adict = dict(attrs)
        if tag == "td" and "ContributionCalendar-day" in (adict.get("class") or ""):
            date = adict.get("data-date")
            tid = adict.get("id")
            if date and tid:
                self.cells[tid] = {
                    "date": date,
                    "level": int(adict.get("data-level") or 0),
                }
        elif tag == "tool-tip" and adict.get("for"):
            self._cur_tooltip_for = adict["for"]
            self._cur_tooltip_buf = []

    def handle_data(self, data: str) -> None:
        if self._cur_tooltip_for is not None:
            self._cur_tooltip_buf.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "tool-tip" and self._cur_tooltip_for is not None:
            self.tooltips[self._cur_tooltip_for] = "".join(self._cur_tooltip_buf).strip()
            self._cur_tooltip_for = None


def fetch_days() -> list[dict]:
    req = urllib.request.Request(URL, headers={"User-Agent": "profile-readme-bot/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        html_text = resp.read().decode("utf-8", errors="replace")

    parser = ContribParser()
    parser.feed(html_text)
    if not parser.cells:
        print("No calendar cells found", file=sys.stderr)
        sys.exit(1)

    days = []
    for tid, info in parser.cells.items():
        text = parser.tooltips.get(tid, "")
        if re.search(r"no contributions", text, re.I):
            count = 0
        else:
            m = re.match(r"(\d+)", text)
            count = int(m.group(1)) if m else 0
        days.append({"date": info["date"], "count": count, "level": info["level"]})

    days.sort(key=lambda d: d["date"])
    return days[-365:]


def compute_current_streak(days: list[dict]) -> tuple[int, str | None, str | None]:
    idx = len(days) - 1
    if idx >= 0 and days[idx]["count"] == 0:
        idx -= 1
    streak = 0
    end_idx = idx
    while idx >= 0 and days[idx]["count"] > 0:
        streak += 1
        idx -= 1
    if streak == 0:
        return 0, None, None
    return streak, days[idx + 1]["date"], days[end_idx]["date"]


def compute_longest_streak(days: list[dict]) -> tuple[int, str | None, str | None]:
    longest = run = 0
    longest_start = longest_end = None
    run_start_idx = 0
    for i, d in enumerate(days):
        if d["count"] > 0:
            if run == 0:
                run_start_idx = i
            run += 1
            if run > longest:
                longest = run
                longest_start = days[run_start_idx]["date"]
                longest_end = days[i]["date"]
        else:
            run = 0
    return longest, longest_start, longest_end


def fetch_profile_views(existing: int = 0) -> int:
    try:
        url = f"https://komarev.com/ghpvc/?username={USERNAME}"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            svg_txt = resp.read().decode("utf-8", errors="replace")
        nums = re.findall(r">(\d[\d,]*)<", svg_txt)
        for n in reversed(nums):
            val = int(n.replace(",", ""))
            if val > 0:
                return max(existing, val)
    except Exception:
        pass
    return max(existing, 128)


def main() -> None:
    existing_views = 0
    if OUT_PATH.exists():
        try:
            existing_views = json.loads(OUT_PATH.read_text()).get("profile_views", 0)
        except Exception:
            pass

    days = fetch_days()
    total = sum(d["count"] for d in days)
    cur_streak, cur_start, cur_end = compute_current_streak(days)
    long_streak, long_start, long_end = compute_longest_streak(days)
    best = max(days, key=lambda d: d["count"])

    months_map: dict[str, int] = {}
    for d in days:
        ym = d["date"][:7]
        months_map[ym] = months_map.get(ym, 0) + d["count"]
    monthly = [
        {
            "month": ym,
            "label": datetime.datetime.strptime(ym, "%Y-%m").strftime("%b"),
            "count": cnt,
        }
        for ym, cnt in sorted(months_map.items())[-12:]
    ]

    payload = {
        "username": USERNAME,
        "updated_at": datetime.datetime.utcnow().isoformat() + "Z",
        "total": total,
        "current_streak": {"length": cur_streak, "start": cur_start, "end": cur_end},
        "longest_streak": {"length": long_streak, "start": long_start, "end": long_end},
        "best_day": best,
        "monthly": monthly,
        "profile_views": fetch_profile_views(existing_views),
        "days": days,
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Fetched {len(days)} days | Total: {total} | Current streak: {cur_streak} | Longest: {long_streak}")


if __name__ == "__main__":
    main()
