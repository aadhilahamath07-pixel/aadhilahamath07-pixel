#!/usr/bin/env python3
"""Generate calm, zero-shake dark + light 3D GitHub profile SVG cards AND
export portfolio/public/github-data.json for the interactive Three.js 3D portfolio.

Animation philosophy:
  - Text, numbers, chips, and cards stay 100% LOCKED, SHARP, and CALM (zero shaking/bobbing).
  - Motion is strictly subtle, slow, cinematic ambient polish:
      * Tilted orbital gyro rings & orbiting particles around the steady portrait
      * Smooth slow-rotating concentric language rings with orbiting tip beads
      * One-time smooth bottom-to-top extrusion of the 3D contribution skyline
      * Gentle shimmer sweeps along thin accent rails & terminal cursor blink
  - Full dark + light mode + prefers-reduced-motion accessibility.
  - Zero external Python dependencies (stdlib only).
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import json
import math
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
AVATAR_PATH = ROOT / "assets" / "avatar.jpg"
OUT_DIR = ROOT / "assets" / "cards"
DATA_OUT = ROOT / "portfolio" / "public" / "github-data.json"
DEFAULT_USER = "aadhilahamath07-pixel"
PORTFOLIO_URL = "aadhilahamath07-pixel.github.io/aadhilahamath07-pixel"

LANG_COLORS_DARK = {
    "Python": "#7CFFCB",
    "Jupyter Notebook": "#FBBF24",
    "HTML": "#FB923C",
    "JavaScript": "#FDE047",
    "TypeScript": "#38BDF8",
    "CSS": "#818CF8",
    "C": "#23C8F5",
    "Java": "#A78BFA",
    "Other": "#64748B",
}
LANG_COLORS_LIGHT = {
    "Python": "#059669",
    "Jupyter Notebook": "#D97706",
    "HTML": "#EA580C",
    "JavaScript": "#CA8A04",
    "TypeScript": "#0284C7",
    "CSS": "#4F46E5",
    "C": "#0891B2",
    "Java": "#7C3AED",
    "Other": "#64748B",
}
SHORT_LANG = {"Jupyter Notebook": "Jupyter"}

PREVIEW_GRID = [
    [0.14, 0.22, 0.34, 0.28, 0.20, 0.32, 0.50, 0.42, 0.26, 0.38, 0.58, 0.44, 0.30, 0.20],
    [0.20, 0.38, 0.54, 0.34, 0.28, 0.48, 0.72, 0.60, 0.34, 0.48, 0.80, 0.62, 0.40, 0.26],
    [0.28, 0.48, 0.78, 0.46, 0.36, 0.64, 0.94, 0.74, 0.44, 0.62, 0.76, 0.78, 0.52, 0.34],
    [0.24, 0.42, 0.62, 0.68, 0.44, 0.52, 0.70, 0.86, 0.56, 0.46, 0.64, 0.68, 0.46, 0.28],
    [0.18, 0.30, 0.44, 0.40, 0.32, 0.38, 0.54, 0.60, 0.40, 0.34, 0.46, 0.50, 0.36, 0.22],
    [0.14, 0.24, 0.36, 0.30, 0.24, 0.30, 0.44, 0.48, 0.32, 0.28, 0.38, 0.34, 0.24, 0.16],
    [0.10, 0.18, 0.26, 0.22, 0.16, 0.22, 0.34, 0.36, 0.24, 0.22, 0.30, 0.26, 0.18, 0.12],
]

THEMES = {
    "dark": {
        "bg1": "#060D1A",
        "bg2": "#0B1629",
        "inner": "#0F1E35",
        "pill_bg": "#0A192D",
        "border": "#1C3554",
        "text": "#F1FBF8",
        "muted": "#8FAAC2",
        "subtle": "#64829E",
        "a1": "#7CFFCB",
        "a2": "#23C8F5",
        "a3": "#A78BFA",
        "a4": "#FBBF24",
        "track": "#152B44",
        "grid_line": "#23C8F5",
        "grid_op": "0.06",
        "shadow_op": "0.35",
        "shadow_col": "#020612",
        "iso_stroke": "#04101B",
        "sheen_col": "#FFFFFF",
        "sheen_op": "0.14",
        "lang_map": LANG_COLORS_DARK,
        "bar_zero": ("#0E2434", "#081825", "#06121C", "#133146"),
        "bar_low": ("#136F7D", "#0A4858", "#072E3E", "#0C6372"),
        "bar_mid": ("#24BDB2", "#0A7982", "#08485B", "#15A7B4"),
        "bar_hi": ("#59F5D2", "#0DAB9F", "#096577", "#23C8F5"),
        "bar_top": ("#9DFFE2", "#14CCB2", "#0B8492", "#7CFFCB"),
    },
    "light": {
        "bg1": "#FFFFFF",
        "bg2": "#F1F6FB",
        "inner": "#EAF2F8",
        "pill_bg": "#F8FBFE",
        "border": "#C9D8E6",
        "text": "#0C1B2A",
        "muted": "#4B6278",
        "subtle": "#6E8397",
        "a1": "#059669",
        "a2": "#0284C7",
        "a3": "#6D28D9",
        "a4": "#D97706",
        "track": "#D6E3EE",
        "grid_line": "#0284C7",
        "grid_op": "0.045",
        "shadow_op": "0.08",
        "shadow_col": "#0F172A",
        "iso_stroke": "#FFFFFF",
        "sheen_col": "#FFFFFF",
        "sheen_op": "0.42",
        "lang_map": LANG_COLORS_LIGHT,
        "bar_zero": ("#E6EEF5", "#D1DCE6", "#C2D0DC", "#B5C5D3"),
        "bar_low": ("#8EEAD0", "#4BC7A8", "#35A88C", "#2E9A7F"),
        "bar_mid": ("#38D3B4", "#12A88E", "#0C8671", "#059669"),
        "bar_hi": ("#1BB5C9", "#088BA8", "#066B86", "#0284C7"),
        "bar_top": ("#6D4CEB", "#5232C9", "#3E22A6", "#6D28D9"),
    },
}


def http_json(url: str, token: str | None = None, payload: dict | None = None) -> dict | list:
    headers = {
        "User-Agent": "aadhilahamath07-pixel-profile-cards",
        "Accept": "application/vnd.github+json",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def compute_streaks(days: list[dict]) -> tuple[int, int]:
    if not days:
        return 0, 0
    longest = 0
    run = 0
    for d in days:
        if int(d.get("contributionCount", 0)) > 0:
            run += 1
            if run > longest:
                longest = run
        else:
            run = 0
    idx = len(days) - 1
    if idx >= 0 and int(days[idx].get("contributionCount", 0)) == 0:
        idx -= 1
    current = 0
    while idx >= 0 and int(days[idx].get("contributionCount", 0)) > 0:
        current += 1
        idx -= 1
    return current, longest


def fetch_github_data(username: str, token: str | None) -> dict:
    data: dict = {
        "username": username,
        "live": False,
        "contributions_year": None,
        "current_streak": None,
        "longest_streak": None,
        "active_days_98": None,
        "max_day_count": None,
        "public_repos": None,
        "total_stars": None,
        "prs": None,
        "issues": None,
        "repo_stars": {},
        "repo_meta": {},
        "calendar_weeks": [],
        "grid": PREVIEW_GRID,
        "languages": [
            ("Python", None),
            ("Jupyter Notebook", None),
            ("HTML", None),
            ("JavaScript", None),
        ],
        "updated_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    }

    try:
        user = http_json(f"https://api.github.com/users/{username}", token)
        if isinstance(user, dict):
            data["public_repos"] = user.get("public_repos")

        repos = http_json(
            f"https://api.github.com/users/{username}/repos?per_page=100&type=owner&sort=pushed",
            token,
        )
        if isinstance(repos, list):
            owned = [r for r in repos if not r.get("fork")]
            data["total_stars"] = sum(int(r.get("stargazers_count", 0)) for r in owned)
            for r in owned:
                nm = r.get("name")
                if nm:
                    data["repo_stars"][nm] = int(r.get("stargazers_count", 0))
                    data["repo_meta"][nm] = {
                        "stars": int(r.get("stargazers_count", 0)),
                        "language": r.get("language") or "",
                        "description": r.get("description") or "",
                        "url": r.get("html_url") or f"https://github.com/{username}/{nm}",
                        "pushed_at": (r.get("pushed_at") or "")[:10],
                    }

            lang_totals: dict[str, int] = {}
            for repo in owned[:30]:
                lang_url = repo.get("languages_url")
                if not lang_url:
                    continue
                try:
                    langs = http_json(lang_url, token)
                    if isinstance(langs, dict):
                        for k, v in langs.items():
                            lang_totals[k] = lang_totals.get(k, 0) + int(v)
                except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
                    continue

            total_bytes = sum(lang_totals.values())
            if total_bytes > 0:
                sorted_langs = sorted(lang_totals.items(), key=lambda kv: kv[1], reverse=True)
                top = sorted_langs[:4]
                used = sum(v for _, v in top)
                result_langs = [(k, round(v * 100.0 / total_bytes, 1)) for k, v in top]
                rem = total_bytes - used
                if rem > 0 and round(rem * 100.0 / total_bytes, 1) >= 0.5:
                    result_langs.append(("Other", round(rem * 100.0 / total_bytes, 1)))
                data["languages"] = result_langs
                data["live"] = True
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        print(f"[warn] REST API fetch failed: {exc}", file=sys.stderr)

    if token:
        query = """
        query($login: String!) {
          user(login: $login) {
            pullRequests(states: [OPEN, CLOSED, MERGED]) { totalCount }
            issues(states: [OPEN, CLOSED]) { totalCount }
            contributionsCollection {
              contributionCalendar {
                totalContributions
                weeks {
                  contributionDays {
                    contributionCount
                    date
                  }
                }
              }
            }
          }
        }
        """
        try:
            gql = http_json(
                "https://api.github.com/graphql",
                token,
                {"query": query, "variables": {"login": username}},
            )
            u = gql.get("data", {}).get("user", {})
            if u.get("pullRequests"):
                data["prs"] = int(u["pullRequests"]["totalCount"])
            if u.get("issues"):
                data["issues"] = int(u["issues"]["totalCount"])

            cal = u.get("contributionsCollection", {}).get("contributionCalendar")
            if cal and cal.get("weeks"):
                data["contributions_year"] = int(cal["totalContributions"])
                all_days = [d for w in cal["weeks"] for d in w.get("contributionDays", [])]
                cur_s, long_s = compute_streaks(all_days)
                data["current_streak"] = cur_s
                data["longest_streak"] = long_s

                # Export last 26 weeks (182 real days) for interactive 3D web portfolio
                data["calendar_weeks"] = [
                    [
                        {"date": d.get("date", ""), "count": int(d.get("contributionCount", 0))}
                        for d in w.get("contributionDays", [])[:7]
                    ]
                    for w in cal["weeks"][-26:]
                ]

                weeks = cal["weeks"][-14:]
                raw = [[0] * len(weeks) for _ in range(7)]
                flat: list[int] = []
                for ci, w in enumerate(weeks):
                    for ri, d in enumerate(w.get("contributionDays", [])[:7]):
                        cnt = int(d.get("contributionCount", 0))
                        raw[ri][ci] = cnt
                        flat.append(cnt)
                mx = max(flat) if flat else 0
                data["max_day_count"] = mx
                data["active_days_98"] = sum(1 for x in flat if x > 0)
                if mx > 0:
                    data["grid"] = [
                        [0.0 if c == 0 else min(1.0, 0.14 + 0.86 * math.sqrt(c / mx)) for c in row]
                        for row in raw
                    ]
                else:
                    data["grid"] = [[0.0] * len(weeks) for _ in range(7)]
                data["live"] = True
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            print(f"[warn] GraphQL fetch failed: {exc}", file=sys.stderr)

    return data


def export_portfolio_json(stats: dict, out_path: Path) -> None:
    """Write live GitHub snapshot consumed by the interactive Three.js portfolio."""
    if not stats.get("live"):
        # Never overwrite a real snapshot with offline preview placeholders
        if out_path.exists():
            print(f"[skip] Keeping existing {out_path} (offline preview mode)")
            return
    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "username": stats.get("username", DEFAULT_USER),
        "updated_utc": stats.get("updated_utc"),
        "live": bool(stats.get("live")),
        "contributions_year": stats.get("contributions_year"),
        "current_streak": stats.get("current_streak"),
        "longest_streak": stats.get("longest_streak"),
        "active_days_98": stats.get("active_days_98"),
        "max_day_count": stats.get("max_day_count"),
        "public_repos": stats.get("public_repos"),
        "total_stars": stats.get("total_stars"),
        "prs": stats.get("prs"),
        "issues": stats.get("issues"),
        "languages": [
            {
                "name": name,
                "pct": pct,
                "color": LANG_COLORS_DARK.get(name, "#23C8F5"),
            }
            for name, pct in stats.get("languages", [])
        ],
        "calendar_weeks": stats.get("calendar_weeks", []),
        "repos": stats.get("repo_meta", {}),
    }
    out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out_path} (live={payload['live']})")


def load_avatar_uri(path: Path) -> str:
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/jpeg;base64,{b64}"


def base_defs(t: dict, uid: str, w: int, h: int) -> str:
    return f"""
<defs>
  <linearGradient id="{uid}_bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="{t['bg1']}"/>
    <stop offset="100%" stop-color="{t['bg2']}"/>
  </linearGradient>
  <linearGradient id="{uid}_bdr" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="{t['a1']}" stop-opacity="0.48"/>
    <stop offset="50%" stop-color="{t['border']}"/>
    <stop offset="100%" stop-color="{t['a3']}" stop-opacity="0.42"/>
  </linearGradient>
  <linearGradient id="{uid}_acc" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{t['a1']}"/>
    <stop offset="50%" stop-color="{t['a2']}"/>
    <stop offset="100%" stop-color="{t['a3']}"/>
  </linearGradient>
  <linearGradient id="{uid}_sheen" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{t['sheen_col']}" stop-opacity="0"/>
    <stop offset="50%" stop-color="{t['sheen_col']}" stop-opacity="{t['sheen_op']}"/>
    <stop offset="100%" stop-color="{t['sheen_col']}" stop-opacity="0"/>
  </linearGradient>
  <pattern id="{uid}_grid" width="32" height="32" patternUnits="userSpaceOnUse">
    <path d="M32 0H0V32" fill="none" stroke="{t['grid_line']}" stroke-opacity="{t['grid_op']}" stroke-width="1"/>
  </pattern>
  <clipPath id="{uid}_cardclip">
    <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="17"/>
  </clipPath>
  <filter id="{uid}_glow" x="-30%" y="-30%" width="160%" height="160%">
    <feGaussianBlur stdDeviation="3.2" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
</defs>
<style>
  .m {{ font-family: ui-monospace, 'JetBrains Mono', 'Cascadia Code', Consolas, monospace; }}
  .s {{ font-family: system-ui, -apple-system, 'Segoe UI', Arial, sans-serif; }}
  @keyframes pulse {{ 0%, 100% {{ opacity: .55; }} 50% {{ opacity: 1; }} }}
  @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
  @keyframes flowDash {{ from {{ stroke-dashoffset: 0; }} to {{ stroke-dashoffset: -180; }} }}
  @media (prefers-reduced-motion: reduce) {{
    *, *::before, *::after {{ animation: none !important; }}
  }}
</style>
<rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="18" fill="url(#{uid}_bg)" stroke="url(#{uid}_bdr)" stroke-width="1.3"/>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="18" fill="url(#{uid}_grid)"/>
"""


def card_header(username: str, stats: dict, avatar_uri: str, theme_name: str, t: dict) -> str:
    w, h = 1280, 368
    uid = f"hdr_{theme_name}"
    live_badge = (
        f"LIVE · {stats['updated_utc']}"
        if stats.get("live") and stats.get("contributions_year") is not None
        else "AI / ML ENGINEERING"
    )
    halo_op = "0.26" if theme_name == "dark" else "0.14"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Aadhil Ahamath — AI and ML Engineering">
{base_defs(t, uid, w, h)}
<defs>
  <clipPath id="{uid}_clip"><circle cx="0" cy="0" r="88"/></clipPath>
  <radialGradient id="{uid}_halo" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="{t['a1']}" stop-opacity="{halo_op}"/>
    <stop offset="60%" stop-color="{t['a2']}" stop-opacity="0.12"/>
    <stop offset="100%" stop-color="{t['a3']}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="{uid}_vig" cx="50%" cy="50%" r="50%">
    <stop offset="70%" stop-color="{t['bg1']}" stop-opacity="0"/>
    <stop offset="100%" stop-color="{t['bg1']}" stop-opacity="0.46"/>
  </radialGradient>
</defs>

<g clip-path="url(#{uid}_cardclip)">
  <!-- Calm subtle perspective grid -->
  <g stroke="{t['a2']}" stroke-opacity="0.13" stroke-width="1" fill="none">
    <path d="M 740 366 L 930 238 L 1120 366 M 820 366 L 975 238 L 1185 366 M 900 366 L 1015 238 L 1260 366"/>
    <path d="M 790 330 H 1240 M 850 296 H 1190 M 905 268 H 1140"/>
  </g>

  <!-- Subtle slow top accent shimmer -->
  <rect x="0" y="0" width="{w}" height="3.5" fill="url(#{uid}_acc)"/>
  <rect x="-280" y="0" width="280" height="3.5" fill="url(#{uid}_sheen)">
    <animateTransform attributeName="transform" type="translate" from="0 0" to="1600 0" dur="7.5s" repeatCount="indefinite"/>
  </rect>
</g>

<!-- Left Identity Column (100% locked, sharp, zero shaking) -->
<g transform="translate(68 66)">
  <rect x="0" y="0" width="{max(220, len(live_badge)*7.6 + 38):.0f}" height="28" rx="14" fill="{t['pill_bg']}" stroke="{t['a1']}" stroke-opacity="0.42"/>
  <circle cx="16" cy="14" r="3.8" fill="{t['a1']}" style="animation:pulse 3s ease-in-out infinite"/>
  <text x="29" y="18.5" class="m" fill="{t['a1']}" font-size="11.5" font-weight="700" letter-spacing="1.1">{escape(live_badge)}</text>

  <text x="0" y="96" class="s" fill="{t['text']}" font-size="56" font-weight="800" letter-spacing="0.5">AADHIL AHAMATH</text>
  <text x="2" y="132" class="m" fill="{t['muted']}" font-size="18">@{escape(username)} · Building intelligent software</text>
  <rect x="2" y="156" width="465" height="2.4" rx="1.2" fill="url(#{uid}_acc)"/>

  <text x="2" y="192" class="s" fill="{t['text']}" font-size="16" font-weight="600">B.E. CSE · Artificial Intelligence &amp; Machine Learning</text>
  <text x="2" y="216" class="m" fill="{t['subtle']}" font-size="13.5">PSG College of Technology · 2025–2029</text>

  <g transform="translate(0 238)" class="m" font-size="11.5" font-weight="600">
    <rect x="0" y="0" width="128" height="28" rx="8" fill="{t['inner']}" stroke="{t['a1']}" stroke-opacity="0.42"/>
    <text x="64" y="18" text-anchor="middle" fill="{t['a1']}">Transformers</text>
    <rect x="140" y="0" width="112" height="28" rx="8" fill="{t['inner']}" stroke="{t['a2']}" stroke-opacity="0.42"/>
    <text x="196" y="18" text-anchor="middle" fill="{t['a2']}">Applied ML</text>
    <rect x="264" y="0" width="126" height="28" rx="8" fill="{t['inner']}" stroke="{t['a3']}" stroke-opacity="0.42"/>
    <text x="327" y="18" text-anchor="middle" fill="{t['a3']}">Local-First AI</text>
    <rect x="402" y="0" width="140" height="28" rx="8" fill="{t['inner']}" stroke="{t['border']}"/>
    <text x="472" y="18" text-anchor="middle" fill="{t['text']}">Python Systems</text>
  </g>
</g>

<!-- Right Steady Portrait + Smooth Slow 3D Orbital Rings -->
<g transform="translate(1022 184)">
  <circle r="128" fill="url(#{uid}_halo)"/>

  <g transform="rotate(-18)">
    <path d="M -138 0 A 138 40 0 0 1 138 0" fill="none" stroke="{t['a3']}" stroke-width="2.2" opacity="0.5"/>
  </g>
  <g transform="rotate(24)">
    <path d="M -124 0 A 124 34 0 0 1 124 0" fill="none" stroke="{t['a2']}" stroke-width="1.6" opacity="0.38"/>
  </g>

  <g>
    <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="42s" repeatCount="indefinite"/>
    <circle r="102" fill="none" stroke="{t['a1']}" stroke-width="1.4" stroke-dasharray="20 12 4 12" opacity="0.52"/>
  </g>

  <circle cy="5" r="91" fill="{t['shadow_col']}" opacity="{t['shadow_op']}"/>
  <circle r="92" fill="{t['bg1']}" stroke="url(#{uid}_acc)" stroke-width="2.8" filter="url(#{uid}_glow)"/>
  <image href="{avatar_uri}" x="-88" y="-88" width="176" height="176" preserveAspectRatio="xMidYMid slice" clip-path="url(#{uid}_clip)"/>
  <circle r="88" fill="url(#{uid}_vig)"/>
  <circle r="88" fill="none" stroke="{t['a1']}" stroke-opacity="0.72" stroke-width="1.5"/>

  <g transform="rotate(-18)">
    <path d="M -138 0 A 138 40 0 0 0 138 0" fill="none" stroke="{t['a1']}" stroke-width="2.4" filter="url(#{uid}_glow)"/>
    <circle r="4" fill="#FFFFFF" filter="url(#{uid}_glow)">
      <animateMotion dur="9s" repeatCount="indefinite" path="M -138 0 A 138 40 0 1 0 138 0 A 138 40 0 1 0 -138 0"/>
    </circle>
  </g>
  <g transform="rotate(24)">
    <path d="M -124 0 A 124 34 0 0 0 124 0" fill="none" stroke="{t['a2']}" stroke-width="1.8" opacity="0.86"/>
  </g>

  <circle cx="66" cy="66" r="10.5" fill="{t['bg1']}" stroke="{t['a1']}" stroke-width="1.8"/>
  <circle cx="66" cy="66" r="4.6" fill="{t['a1']}" style="animation:pulse 2.8s ease-in-out infinite"/>
</g>
</svg>"""


def card_about(theme_name: str, t: dict) -> str:
    w, h = 1280, 290
    uid = f"abt_{theme_name}"
    entries = [
        ("head", "PythonMind", "custom PyTorch decoder-only Transformer + Qwen2.5-Coder Pro track", "flagship", t["a1"]),
        ("feat", "JARVIS", "local-first AI assistant with Ollama, memory &amp; optional voice", "private · active", t["a3"]),
        ("lab ", "Al–Cu Welding ML", "source-aware ML research pipeline with grouped validation", "exploratory", t["a4"]),
        ("ship", "Legioners-Project", "FastAPI + YOLO pothole detection connected to React/Vite dashboard", "full-stack", t["a2"]),
        ("init", "PSG Tech (2025–29)", "B.E. CSE (AI &amp; ML) — build to understand, measure before claiming", "origin", t["muted"]),
    ]
    rows_svg = []
    for i, (tag, title, desc, meta, col) in enumerate(entries):
        y = 104 + i * 38
        rows_svg.append(
            f'<circle cx="72" cy="{y - 4}" r="6" fill="{t["bg1"]}" stroke="{col}" stroke-width="2.4"/>'
            f'<circle cx="72" cy="{y - 4}" r="2.2" fill="{col}"/>'
            f'<text x="98" y="{y}" class="m" fill="{col}" font-size="12.5" font-weight="700">{tag}</text>'
            f'<text x="150" y="{y}" class="m" fill="{t["text"]}" font-size="14" font-weight="700">{title}</text>'
            f'<text x="342" y="{y}" class="s" fill="{t["muted"]}" font-size="13.5">{desc}</text>'
            f'<rect x="1088" y="{y - 16}" width="142" height="22" rx="11" fill="{t["inner"]}" stroke="{col}" stroke-opacity="0.45"/>'
            f'<text x="1159" y="{y - 1}" text-anchor="middle" class="m" fill="{col}" font-size="10.8">{meta}</text>'
        )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="About Aadhil Ahamath as a git log">
{base_defs(t, uid, w, h)}
<text x="48" y="48" class="m" fill="{t['a1']}" font-size="12.5" font-weight="700" letter-spacing="2">◈ SYSTEM PROFILE  /  GIT LOG --ONELINE</text>
<text x="1230" y="48" text-anchor="end" class="m" fill="{t['subtle']}" font-size="11.5">evidence-led · testable · honest</text>
<line x1="48" y1="66" x2="1232" y2="66" stroke="{t['border']}" stroke-width="1"/>
<path id="{uid}_rail" d="M 72 254 L 72 98" fill="none" stroke="url(#{uid}_acc)" stroke-width="2.2" opacity="0.65"/>
<circle r="3.6" fill="{t['a1']}" filter="url(#{uid}_glow)">
  <animateMotion dur="6s" repeatCount="indefinite"><mpath href="#{uid}_rail"/></animateMotion>
</circle>
{''.join(rows_svg)}
</svg>"""


def card_stack(theme_name: str, t: dict) -> str:
    w, h = 1280, 272
    uid = f"stk_{theme_name}"
    groups = [
        ("01 / LANGUAGES", t["a1"], ["Python", "C", "Java", "JavaScript"]),
        ("02 / AI &amp; ML", t["a2"], ["PyTorch", "scikit-learn", "Hugging Face", "Ollama"]),
        ("03 / APPLICATION", t["a3"], ["FastAPI", "React", "HTML5", "CSS3"]),
        ("04 / TOOLS", t["a4"], ["Git", "GitHub", "VS Code", "Actions"]),
    ]
    blocks = []
    gx0, bw, gap = 44, 282, 20
    for i, (label, col, items) in enumerate(groups):
        x = gx0 + i * (bw + gap)
        pills = []
        px, py = 18, 56
        for item in items:
            pw = max(72, len(item) * 8.2 + 26)
            if px + pw > bw - 14:
                px = 18
                py += 40
            pills.append(
                f'<rect x="{px}" y="{py + 2}" width="{pw:.0f}" height="30" rx="8" fill="{t["shadow_col"]}" opacity="{t["shadow_op"]}"/>'
                f'<rect x="{px}" y="{py}" width="{pw:.0f}" height="30" rx="8" fill="{t["pill_bg"]}" stroke="{col}" stroke-opacity="0.44"/>'
                f'<text x="{px + pw/2:.1f}" y="{py + 19.5}" text-anchor="middle" class="m" fill="{t["text"]}" font-size="12" font-weight="600">{item}</text>'
            )
            px += pw + 10
        blocks.append(
            f'<g transform="translate({x} 84)">'
            f'<rect x="0" y="4" width="{bw}" height="154" rx="14" fill="{t["shadow_col"]}" opacity="{t["shadow_op"]}"/>'
            f'<rect x="0" y="0" width="{bw}" height="154" rx="14" fill="{t["inner"]}" stroke="{t["border"]}" stroke-width="1.2"/>'
            f'<rect x="0" y="0" width="{bw}" height="3.5" rx="1.8" fill="{col}"/>'
            f'<text x="18" y="34" class="m" fill="{col}" font-size="11.5" font-weight="700" letter-spacing="1.2">{label}</text>'
            f'{"".join(pills)}'
            f'</g>'
        )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Technology Toolkit">
{base_defs(t, uid, w, h)}
<text x="44" y="48" class="m" fill="{t['a2']}" font-size="12.5" font-weight="700" letter-spacing="2">◈ TECHNOLOGY TOOLKIT</text>
<text x="1236" y="48" text-anchor="end" class="m" fill="{t['subtle']}" font-size="11.5">no inflated proficiency ratings</text>
{''.join(blocks)}
</svg>"""


def card_stats(stats: dict, theme_name: str, t: dict) -> str:
    w, h = 628, 286
    uid = f"sts_{theme_name}"
    items = [
        ("COMMITS · 1Y", f"{stats['contributions_year']:,}" if stats.get("contributions_year") is not None else "—", t["a1"]),
        ("PULL REQUESTS", f"{stats['prs']:,}" if stats.get("prs") is not None else "—", t["a2"]),
        ("ISSUES", f"{stats['issues']:,}" if stats.get("issues") is not None else "—", t["a3"]),
        ("STARS OWNED", f"{stats['total_stars']:,}" if stats.get("total_stars") is not None else "—", t["a4"]),
        ("PUBLIC REPOS", f"{stats['public_repos']:,}" if stats.get("public_repos") is not None else "—", t["a1"]),
        ("ACTIVE / 98D", f"{stats['active_days_98']}" if stats.get("active_days_98") is not None else "—", t["a2"]),
    ]
    tiles = []
    tw, th, gx, gy = 178, 86, 30, 78
    for i, (label, val, col) in enumerate(items):
        r, c = divmod(i, 3)
        x = gx + c * (tw + 17)
        y = gy + r * (th + 16)
        tiles.append(
            f'<g transform="translate({x} {y})">'
            f'<rect x="0" y="3" width="{tw}" height="{th}" rx="12" fill="{t["shadow_col"]}" opacity="{t["shadow_op"]}"/>'
            f'<rect x="0" y="0" width="{tw}" height="{th}" rx="12" fill="{t["inner"]}" stroke="{t["border"]}" stroke-width="1.1"/>'
            f'<rect x="14" y="14" width="28" height="3.5" rx="1.8" fill="{col}"/>'
            f'<text x="14" y="38" class="m" fill="{t["muted"]}" font-size="10.2" letter-spacing="0.9">{label}</text>'
            f'<text x="14" y="70" class="m" fill="{t["text"]}" font-size="28" font-weight="800">{escape(val)}</text>'
            f'</g>'
        )
    sub = "live via GitHub API" if stats.get("live") else "syncs on Actions"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GitHub Stats">
{base_defs(t, uid, w, h)}
<g clip-path="url(#{uid}_cardclip)">
  <rect x="-180" y="0" width="180" height="2.5" fill="url(#{uid}_sheen)">
    <animateTransform attributeName="transform" type="translate" from="0 0" to="900 0" dur="8s" repeatCount="indefinite"/>
  </rect>
</g>
<text x="30" y="44" class="m" fill="{t['a1']}" font-size="12" font-weight="700" letter-spacing="1.8">◈ GITHUB SIGNAL</text>
<text x="598" y="44" text-anchor="end" class="m" fill="{t['subtle']}" font-size="10.8">{escape(sub)}</text>
{''.join(tiles)}
</svg>"""


def card_languages(stats: dict, theme_name: str, t: dict) -> str:
    w, h = 628, 286
    uid = f"lng_{theme_name}"
    langs = stats["languages"][:5]
    has_pct = any(p is not None for _, p in langs)
    lmap = t["lang_map"]
    radii = [78, 63, 48, 33, 20]
    fallback = [0.68, 0.48, 0.36, 0.25, 0.14]
    rot_durs = [32, 40, 48, 56, 64]

    rings = []
    bars = []
    for i, (name, pct) in enumerate(langs):
        col = lmap.get(name, t["a2"])
        rad = radii[i]
        circ = 2 * math.pi * rad
        frac = max(0.06, min(0.95, (pct / 100.0) if pct is not None else fallback[i]))
        dash = circ * frac
        a_from, a_to = ("0", "360") if i % 2 == 0 else ("360", "0")

        rings.append(f'<circle r="{rad}" fill="none" stroke="{t["track"]}" stroke-width="7.5"/>')
        rings.append(
            f'<g>'
            f'<animateTransform attributeName="transform" type="rotate" from="{a_from}" to="{a_to}" dur="{rot_durs[i]}s" repeatCount="indefinite"/>'
            f'<circle r="{rad}" fill="none" stroke="{col}" stroke-width="8" stroke-linecap="round" '
            f'stroke-dasharray="{dash:.1f} {circ - dash:.1f}"/>'
            f'<circle cx="{rad}" cy="0" r="{3.2 if i < 3 else 2.5}" fill="{col}"/>'
            f'</g>'
        )

        disp = SHORT_LANG.get(name, name)
        pct_txt = f"{pct:.1f}%" if pct is not None else "—"
        by = 86 + i * 36
        bw_val = max(12.0, 298.0 * frac)
        bars.append(
            f'<circle cx="294" cy="{by + 6}" r="4.5" fill="{col}"/>'
            f'<text x="308" y="{by + 10}" class="m" fill="{t["text"]}" font-size="12.5" font-weight="600">{escape(disp)}</text>'
            f'<text x="594" y="{by + 10}" text-anchor="end" class="m" fill="{t["muted"]}" font-size="12">{pct_txt}</text>'
            f'<rect x="294" y="{by + 18}" width="300" height="6" rx="3" fill="{t["track"]}"/>'
            f'<rect x="294" y="{by + 18}" width="0" height="6" rx="3" fill="{col}">'
            f'<animate attributeName="width" from="0" to="{bw_val:.1f}" dur="1.3s" begin="{i*0.12:.2f}s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.16 1 0.3 1"/>'
            f'</rect>'
        )

    sub = "owned repos · byte %" if has_pct else "no invented %"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Language Breakdown">
{base_defs(t, uid, w, h)}
<g clip-path="url(#{uid}_cardclip)">
  <rect x="-180" y="0" width="180" height="2.5" fill="url(#{uid}_sheen)">
    <animateTransform attributeName="transform" type="translate" from="0 0" to="900 0" dur="8.5s" repeatCount="indefinite"/>
  </rect>
</g>
<text x="30" y="44" class="m" fill="{t['a2']}" font-size="12" font-weight="700" letter-spacing="1.8">◈ LANGUAGES</text>
<text x="598" y="44" text-anchor="end" class="m" fill="{t['subtle']}" font-size="10.8">{escape(sub)}</text>
<g transform="translate(148 164)">
  {''.join(rings)}
</g>
{''.join(bars)}
</svg>"""


def bar_shade(v: float, t: dict) -> tuple[str, str, str, str]:
    if v <= 0.001:
        return t["bar_zero"]
    if v >= 0.78:
        return t["bar_top"]
    if v >= 0.52:
        return t["bar_hi"]
    if v >= 0.28:
        return t["bar_mid"]
    return t["bar_low"]


def bar_polys(cx: float, cy: float, bw: float, bd: float, h: float) -> tuple[str, str, str]:
    tp, rp, bp, lp = (cx, cy - bd), (cx + bw, cy), (cx, cy + bd), (cx - bw, cy)
    lf = f"{lp[0]:.1f},{lp[1]:.1f} {bp[0]:.1f},{bp[1]:.1f} {bp[0]:.1f},{bp[1]-h:.1f} {lp[0]:.1f},{lp[1]-h:.1f}"
    rf = f"{bp[0]:.1f},{bp[1]:.1f} {rp[0]:.1f},{rp[1]:.1f} {rp[0]:.1f},{rp[1]-h:.1f} {bp[0]:.1f},{bp[1]-h:.1f}"
    tf = f"{tp[0]:.1f},{tp[1]-h:.1f} {rp[0]:.1f},{rp[1]-h:.1f} {bp[0]:.1f},{bp[1]-h:.1f} {lp[0]:.1f},{lp[1]-h:.1f}"
    return lf, rf, tf


def card_streak_skyline(stats: dict, theme_name: str, t: dict) -> str:
    w, h = 1280, 392
    uid = f"sky_{theme_name}"
    grid = stats["grid"]
    rows = len(grid)
    cols = len(grid[0]) if rows else 0

    ox, oy = 708.0, 160.0
    dx, dy = 35.0, 10.5
    rx, ry = -35.0, 10.5
    bw, bd = 26.5, 8.0
    max_h = 104.0

    def iso(c: float, r: float, z: float = 0.0) -> tuple[float, float]:
        return (ox + c * dx + r * rx, oy + c * dy + r * ry - z)

    flines = []
    for c in range(cols + 1):
        x1, y1 = iso(c - 0.5, -0.5, 0)
        x2, y2 = iso(c - 0.5, rows - 0.5, 0)
        flines.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"/>')
    for r in range(rows + 1):
        x1, y1 = iso(-0.5, r - 0.5, 0)
        x2, y2 = iso(cols - 0.5, r - 0.5, 0)
        flines.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"/>')

    cells = sorted(((r, c) for r in range(rows) for c in range(cols)), key=lambda rc: (rc[0] + rc[1], rc[0]))
    bars = []
    for r, c in cells:
        v = grid[r][c]
        bh = 4.5 if v <= 0.001 else (10.0 + v * max_h)
        cx, cy = iso(c, r, 0)
        ct, cl, cr, cg = bar_shade(v, t)
        lf, rf, tf = bar_polys(cx, cy, bw, bd, bh)

        if v > 0.001:
            # Smooth one-time bottom-to-top extrusion that settles razor-sharp (zero shaking!)
            lf0, rf0, tf0 = bar_polys(cx, cy, bw, bd, 2.0)
            dly = 0.06 + c * 0.06 + r * 0.03
            cap = (
                f'<polygon points="{tf0}" fill="none" stroke="{cg}" stroke-width="0.9" opacity="0.85">'
                f'<animate attributeName="points" from="{tf0}" to="{tf}" begin="{dly:.2f}s" dur="1.15s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.16 1 0.3 1"/>'
                f'</polygon>'
                if v >= 0.55
                else ""
            )
            bars.append(
                f'<polygon points="{lf0}" fill="{cl}" stroke="{t["iso_stroke"]}" stroke-width="0.45">'
                f'<animate attributeName="points" from="{lf0}" to="{lf}" begin="{dly:.2f}s" dur="1.15s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.16 1 0.3 1"/>'
                f'</polygon>'
                f'<polygon points="{rf0}" fill="{cr}" stroke="{t["iso_stroke"]}" stroke-width="0.45">'
                f'<animate attributeName="points" from="{rf0}" to="{rf}" begin="{dly:.2f}s" dur="1.15s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.16 1 0.3 1"/>'
                f'</polygon>'
                f'<polygon points="{tf0}" fill="{ct}" stroke="{t["iso_stroke"]}" stroke-width="0.4">'
                f'<animate attributeName="points" from="{tf0}" to="{tf}" begin="{dly:.2f}s" dur="1.15s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.16 1 0.3 1"/>'
                f'</polygon>{cap}'
            )
        else:
            bars.append(
                f'<polygon points="{lf}" fill="{cl}" stroke="{t["iso_stroke"]}" stroke-width="0.45"/>'
                f'<polygon points="{rf}" fill="{cr}" stroke="{t["iso_stroke"]}" stroke-width="0.45"/>'
                f'<polygon points="{tf}" fill="{ct}" stroke="{t["iso_stroke"]}" stroke-width="0.4"/>'
            )

    tot_yr = f"{stats['contributions_year']:,}" if stats.get("contributions_year") is not None else "—"
    cur_s = f"{stats['current_streak']}d" if stats.get("current_streak") is not None else "—"
    long_s = f"{stats['longest_streak']}d" if stats.get("longest_streak") is not None else "—"
    peak = f"{stats['max_day_count']}" if stats.get("max_day_count") is not None else "—"
    sub = "14 weeks · 98 real days via GitHub Actions" if stats.get("contributions_year") is not None else "illustrative shape · real data via Actions"

    kpis = [
        ("TOTAL (1Y)", tot_yr, t["a1"]),
        ("CURRENT STREAK", cur_s, t["a2"]),
        ("LONGEST STREAK", long_s, t["a3"]),
        ("PEAK DAY", peak, t["a4"]),
    ]
    kpi_svg = []
    for i, (lbl, val, col) in enumerate(kpis):
        rr, cc = divmod(i, 2)
        kx = 44 + cc * 196
        ky = 122 + rr * 116
        kpi_svg.append(
            f'<g transform="translate({kx} {ky})">'
            f'<rect x="0" y="3" width="180" height="90" rx="13" fill="{t["shadow_col"]}" opacity="{t["shadow_op"]}"/>'
            f'<rect x="0" y="0" width="180" height="90" rx="13" fill="{t["inner"]}" stroke="{t["border"]}" stroke-width="1.1"/>'
            f'<rect x="16" y="16" width="32" height="3.5" rx="1.75" fill="{col}"/>'
            f'<text x="16" y="40" class="m" fill="{t["muted"]}" font-size="10.2" letter-spacing="0.8">{lbl}</text>'
            f'<text x="16" y="74" class="m" fill="{t["text"]}" font-size="30" font-weight="800">{escape(val)}</text>'
            f'</g>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="3D Contribution Skyline and Streak">
{base_defs(t, uid, w, h)}
<text x="44" y="48" class="m" fill="{t['a1']}" font-size="12.5" font-weight="700" letter-spacing="2">◈ 3D CONTRIBUTION SKYLINE &amp; STREAK</text>
<text x="1236" y="48" text-anchor="end" class="m" fill="{t['subtle']}" font-size="11.2">{escape(sub)}</text>
<line x1="44" y1="68" x2="1236" y2="68" stroke="{t['border']}" stroke-width="1"/>
{''.join(kpi_svg)}
<g stroke="{t['a2']}" stroke-opacity="0.18" stroke-width="0.9">{''.join(flines)}</g>
<g>{''.join(bars)}</g>
</svg>"""


def card_projects_heading(theme_name: str, t: dict) -> str:
    w, h = 1280, 72
    uid = f"ph_{theme_name}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Featured Builds">
{base_defs(t, uid, w, h)}
<text x="44" y="42" class="m" fill="{t['a1']}" font-size="15" font-weight="700" letter-spacing="2.4">◈ FEATURED BUILDS</text>
<rect x="278" y="35" width="740" height="2" rx="1" fill="url(#{uid}_acc)" opacity="0.5"/>
<circle cx="278" cy="36" r="3.6" fill="{t['a1']}" filter="url(#{uid}_glow)">
  <animate attributeName="cx" values="278;1018;278" dur="9s" repeatCount="indefinite" calcMode="spline" keyTimes="0;0.5;1" keySplines="0.42 0 0.58 1;0.42 0 0.58 1"/>
</circle>
<text x="1236" y="42" text-anchor="end" class="m" fill="{t['subtle']}" font-size="11.5">click any card to open repo →</text>
</svg>"""


def mini_iso_icon(kind: str, col: str) -> str:
    if kind == "layers":
        return (
            f'<g transform="translate(558 58)">'
            f'<polygon points="0,12 24,0 48,12 24,24" fill="{col}" fill-opacity="0.22" stroke="{col}" stroke-width="1.3"/>'
            f'<polygon points="0,2 24,-10 48,2 24,14" fill="{col}" fill-opacity="0.34" stroke="{col}" stroke-width="1.3"/>'
            f'<polygon points="0,-8 24,-20 48,-8 24,4" fill="{col}" fill-opacity="0.5" stroke="{col}" stroke-width="1.4"/>'
            f'</g>'
        )
    if kind == "box":
        return (
            f'<g transform="translate(558 58)">'
            f'<polygon points="24,-20 46,-8 46,16 24,28 2,16 2,-8" fill="{col}" fill-opacity="0.16" stroke="{col}" stroke-width="1.4"/>'
            f'<path d="M2,-8 L24,4 L46,-8 M24,4 L24,28" fill="none" stroke="{col}" stroke-width="1.3"/>'
            f'</g>'
        )
    if kind == "hub":
        return (
            f'<g transform="translate(582 58)">'
            f'<g><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="28s" repeatCount="indefinite"/>'
            f'<circle r="22" fill="none" stroke="{col}" stroke-opacity="0.4" stroke-dasharray="4 4"/>'
            f'<circle cx="22" cy="0" r="2.8" fill="{col}"/>'
            f'<circle cx="-11" cy="19" r="2.4" fill="{col}"/>'
            f'<circle cx="-11" cy="-19" r="2.4" fill="{col}"/></g>'
            f'<polygon points="0,-10 9,-5 9,5 0,10 -9,5 -9,-5" fill="{col}" fill-opacity="0.48" stroke="{col}" stroke-width="1.3"/>'
            f'</g>'
        )
    if kind == "prism":
        return (
            f'<g transform="translate(558 58)">'
            f'<polygon points="0,12 24,0 48,12 24,24" fill="{col}" fill-opacity="0.2" stroke="{col}" stroke-width="1.2"/>'
            f'<rect x="14" y="-8" width="8" height="18" rx="1.5" fill="{col}" fill-opacity="0.65"/>'
            f'<rect x="26" y="-18" width="8" height="28" rx="1.5" fill="{col}" fill-opacity="0.88"/>'
            f'</g>'
        )
    if kind == "chip":
        return (
            f'<g transform="translate(558 58)">'
            f'<polygon points="24,-14 44,-3 44,12 24,23 4,12 4,-3" fill="{col}" fill-opacity="0.28" stroke="{col}" stroke-width="1.4"/>'
            f'<path d="M4,-3 L24,8 L44,-3 M24,8 L24,23" fill="none" stroke="{col}" stroke-width="1.2"/>'
            f'</g>'
        )
    return (
        f'<g transform="translate(560 44)" fill="{col}" fill-opacity="0.45" stroke="{col}" stroke-width="1.1">'
        f'<rect x="0" y="0" width="14" height="14" rx="3"/><rect x="20" y="0" width="14" height="14" rx="3"/>'
        f'<rect x="0" y="20" width="14" height="14" rx="3"/><rect x="20" y="20" width="14" height="14" rx="3"/>'
        f'</g>'
    )


def card_project(idx: int, proj: dict, theme_name: str, t: dict) -> str:
    w, h = 628, 214
    uid = f"prj{idx}_{theme_name}"
    col = proj["color"]
    tags_svg = []
    tx = 186 if proj["lang"] else 28
    for tg in proj["tags"]:
        tw = max(56, len(tg) * 7.2 + 22)
        tags_svg.append(
            f'<rect x="{tx}" y="158" width="{tw:.0f}" height="26" rx="7" fill="{t["inner"]}" stroke="{t["border"]}"/>'
            f'<text x="{tx + tw/2:.1f}" y="175" text-anchor="middle" class="m" fill="{t["muted"]}" font-size="11">{escape(tg)}</text>'
        )
        tx += tw + 9

    star_txt = f"★ {proj['stars']}" if proj.get("stars") is not None and proj["stars"] > 0 else proj.get("badge", "")
    star_svg = (
        f'<text x="598" y="175" text-anchor="end" class="m" fill="{col}" font-size="11.5" font-weight="700">{escape(star_txt)}</text>'
        if star_txt
        else ""
    )
    lang_svg = (
        f'<circle cx="36" cy="171" r="4.8" fill="{col}"/>'
        f'<text x="49" y="175" class="m" fill="{t["text"]}" font-size="12" font-weight="600">{escape(proj["lang"])}</text>'
        if proj["lang"]
        else ""
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(proj['title'])}">
{base_defs(t, uid, w, h)}
<rect x="0.75" y="0.75" width="{w - 1.5}" height="3.5" rx="1.8" fill="{col}"/>
<text x="28" y="42" class="m" fill="{col}" font-size="11" font-weight="700" letter-spacing="1.4">{escape(proj['num'])}</text>
<text x="28" y="74" class="m" fill="{t['text']}" font-size="22" font-weight="800">{escape(proj['title'])}</text>
<text x="28" y="108" class="s" fill="{t['muted']}" font-size="13.8">{escape(proj['line1'])}</text>
<text x="28" y="129" class="s" fill="{t['muted']}" font-size="13.8">{escape(proj['line2'])}</text>
{mini_iso_icon(proj['icon'], col)}
<line x1="28" y1="146" x2="600" y2="146" stroke="{t['border']}" stroke-width="1" opacity="0.65"/>
{lang_svg}
{''.join(tags_svg)}
{star_svg}
</svg>"""


def card_portfolio_cta(theme_name: str, t: dict) -> str:
    """Clean, rock-steady CTA banner linking to the live interactive Three.js 3D site."""
    w, h = 1280, 96
    uid = f"cta_{theme_name}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Launch interactive 3D WebGL portfolio">
{base_defs(t, uid, w, h)}
<g clip-path="url(#{uid}_cardclip)">
  <rect x="0" y="0" width="{w}" height="3" fill="url(#{uid}_acc)"/>
  <rect x="-320" y="0" width="320" height="{h}" fill="url(#{uid}_sheen)" opacity="0.35">
    <animateTransform attributeName="transform" type="translate" from="0 0" to="1680 0" dur="7s" repeatCount="indefinite"/>
  </rect>
</g>
<circle cx="52" cy="48" r="7" fill="{t['a1']}" style="animation:pulse 2.6s ease-in-out infinite"/>
<text x="76" y="44" class="m" fill="{t['text']}" font-size="16" font-weight="800" letter-spacing="1">LAUNCH INTERACTIVE 3D PORTFOLIO</text>
<text x="76" y="66" class="m" fill="{t['muted']}" font-size="12">Orbit the 3D contribution city · inspect projects in WebGL · filter languages live · {PORTFOLIO_URL}</text>
<rect x="1044" y="26" width="196" height="44" rx="11" fill="{t['inner']}" stroke="{t['a1']}" stroke-opacity="0.72" stroke-width="1.4"/>
<text x="1142" y="53" text-anchor="middle" class="m" fill="{t['a1']}" font-size="13" font-weight="700" letter-spacing="0.8">OPEN 3D SITE ↗</text>
</svg>"""


def card_link(key: str, title: str, handle: str, col: str, glyph: str, theme_name: str, t: dict) -> str:
    w, h = 302, 102
    uid = f"lnk_{key}_{theme_name}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}: {escape(handle)}">
{base_defs(t, uid, w, h)}
<rect x="20" y="25" width="52" height="52" rx="13" fill="{t['inner']}" stroke="{col}" stroke-opacity="0.5"/>
<g transform="translate(46 51)" stroke="{col}" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{glyph}</g>
<text x="88" y="47" class="m" fill="{t['text']}" font-size="15.5" font-weight="700">{escape(title)}</text>
<text x="88" y="69" class="m" fill="{t['muted']}" font-size="11.5">{escape(handle)}</text>
<text x="278" y="56" text-anchor="end" class="m" fill="{col}" font-size="16">↗</text>
</svg>"""


def card_footer(theme_name: str, t: dict) -> str:
    w, h = 1280, 118
    uid = f"ftr_{theme_name}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="git push origin main">
{base_defs(t, uid, w, h)}
<rect x="0.75" y="{h - 4.75}" width="{w - 1.5}" height="3.5" rx="1.8" fill="url(#{uid}_acc)"/>
<text x="48" y="54" class="m" fill="{t['a1']}" font-size="18" font-weight="700">$</text>
<text x="72" y="54" class="m" fill="{t['text']}" font-size="18" font-weight="700">git push origin main</text>
<rect x="304" y="37" width="10" height="20" rx="2" fill="{t['a1']}" style="animation:blink 1.1s steps(1,end) infinite"/>
<text x="48" y="84" class="m" fill="{t['muted']}" font-size="12.5">Everything up-to-date · open to learning, collaboration &amp; engineering discussions</text>
<text x="1232" y="64" text-anchor="end" class="m" fill="{t['a2']}" font-size="12" font-weight="700" letter-spacing="1.6">LEARN DEEPLY · BUILD DELIBERATELY · VALIDATE CAREFULLY</text>
</svg>"""


def build_projects(stats: dict, t: dict) -> list[dict]:
    stars = stats.get("repo_stars", {})
    n_repos = stats.get("public_repos")
    repo_badge = f"{n_repos} public repos" if n_repos is not None else "GitHub"
    return [
        {
            "num": "01 / FLAGSHIP AI/ML",
            "title": "pythonmind",
            "line1": "Custom PyTorch decoder-only Transformer + BPE",
            "line2": "tokenizer, eval suite & Qwen2.5-Coder Pro track.",
            "lang": "Python",
            "tags": ["PyTorch", "SLM", "Benchmarks"],
            "icon": "layers",
            "color": t["a1"],
            "stars": stars.get("pythonmind"),
            "badge": "flagship",
        },
        {
            "num": "02 / FULL-STACK CV",
            "title": "Legioners-Project",
            "line1": "YOLO pothole detection via FastAPI connected to",
            "line2": "a React/Vite inspection dashboard & SQLite.",
            "lang": "Python",
            "tags": ["FastAPI", "YOLO", "React"],
            "icon": "box",
            "color": t["a2"],
            "stars": stars.get("Legioners-Project"),
            "badge": "prototype",
        },
        {
            "num": "03 / ASSISTANT SYSTEMS",
            "title": "JARVIS",
            "line1": "Private, local-first assistant powered by Ollama",
            "line2": "with persistent memory & optional voice I/O.",
            "lang": "Private",
            "tags": ["Ollama", "Memory", "Voice"],
            "icon": "hub",
            "color": t["a3"],
            "stars": None,
            "badge": "private · active",
        },
        {
            "num": "04 / APPLIED RESEARCH",
            "title": "AlCu-Laser-Welding-ML",
            "line1": "Source-aware ML workflow for Al–Cu laser welding",
            "line2": "with provenance tracking & grouped evaluation.",
            "lang": "Jupyter",
            "tags": ["Research", "Provenance", "ML"],
            "icon": "prism",
            "color": t["a4"],
            "stars": stars.get("AlCu-Laser-Welding-ML"),
            "badge": "research",
        },
        {
            "num": "05 / COMPACT MODELS",
            "title": "python-slm",
            "line1": "Compact decoder-only SLM experiments exploring",
            "line2": "CPU-friendly inference & prompt validation.",
            "lang": "Python",
            "tags": ["SLM", "CPU", "Inference"],
            "icon": "chip",
            "color": t["a1"],
            "stars": stars.get("python-slm"),
            "badge": "experiments",
        },
        {
            "num": "06 / EXPLORE ALL",
            "title": "All Repositories →",
            "line1": "Browse source code, experiments, notebooks,",
            "line2": "calculators & learning repositories on GitHub.",
            "lang": "GitHub",
            "tags": ["Open Source", "Experiments"],
            "icon": "grid",
            "color": t["a2"],
            "stars": None,
            "badge": repo_badge,
        },
    ]


def write_card(name: str, content: str) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / name).write_text(content.strip() + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate calm 3D SVG profile cards + JSON export.")
    parser.add_argument("--username", default=os.environ.get("GITHUB_USERNAME", DEFAULT_USER))
    parser.add_argument("--avatar", type=Path, default=AVATAR_PATH)
    parser.add_argument("--preview", action="store_true", help="Skip API calls.")
    args = parser.parse_args()

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    avatar_uri = load_avatar_uri(args.avatar)

    if args.preview:
        stats = {
            "username": args.username,
            "live": False,
            "contributions_year": None,
            "current_streak": None,
            "longest_streak": None,
            "active_days_98": None,
            "max_day_count": None,
            "public_repos": None,
            "total_stars": None,
            "prs": None,
            "issues": None,
            "repo_stars": {},
            "repo_meta": {},
            "calendar_weeks": [],
            "grid": PREVIEW_GRID,
            "languages": [
                ("Python", None),
                ("Jupyter Notebook", None),
                ("HTML", None),
                ("JavaScript", None),
            ],
            "updated_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        }
    else:
        stats = fetch_github_data(args.username, token)

    export_portfolio_json(stats, DATA_OUT)

    link_defs = [
        ("github", "GitHub", f"@{args.username}", lambda t: t["a1"],
         '<circle cx="0" cy="-2" r="9"/><path d="M-3.5 7v-3a2 2 0 0 1 7 0v3M-7 2l3 2"/>'),
        ("linkedin", "LinkedIn", "aadhil-ahamath", lambda t: t["a2"],
         '<rect x="-9" y="-9" width="18" height="18" rx="3"/><path d="M-4.5 -2v6.5M-4.5 -5.2v.2M0.5 4.5v-4a2.2 2.2 0 0 1 4.4 0v4"/>'),
        ("app", "Live App", "PythonMind Streamlit", lambda t: t["a3"],
         '<polygon points="0,-10 9,0 0,10 -9,0"/><circle cx="0" cy="0" r="2.5"/>'),
        ("email", "Email", "Send an email", lambda t: t["a4"],
         '<rect x="-10" y="-7" width="20" height="14" rx="2"/><path d="M-9 -6l9 7 9-7"/>'),
    ]

    count = 0
    for theme_name, t in THEMES.items():
        write_card(f"header-{theme_name}.svg", card_header(args.username, stats, avatar_uri, theme_name, t)); count += 1
        write_card(f"cta-3d-{theme_name}.svg", card_portfolio_cta(theme_name, t)); count += 1
        write_card(f"about-{theme_name}.svg", card_about(theme_name, t)); count += 1
        write_card(f"stack-{theme_name}.svg", card_stack(theme_name, t)); count += 1
        write_card(f"stats-{theme_name}.svg", card_stats(stats, theme_name, t)); count += 1
        write_card(f"languages-{theme_name}.svg", card_languages(stats, theme_name, t)); count += 1
        write_card(f"streak-{theme_name}.svg", card_streak_skyline(stats, theme_name, t)); count += 1
        write_card(f"projects-heading-{theme_name}.svg", card_projects_heading(theme_name, t)); count += 1
        for i, proj in enumerate(build_projects(stats, t), start=1):
            write_card(f"project-{i}-{theme_name}.svg", card_project(i, proj, theme_name, t)); count += 1
        for key, title, handle, cfn, glyph in link_defs:
            write_card(f"link-{key}-{theme_name}.svg", card_link(key, title, handle, cfn(t), glyph, theme_name, t)); count += 1
        write_card(f"footer-{theme_name}.svg", card_footer(theme_name, t)); count += 1

    print(f"Generated {count} calm SVG cards in {OUT_DIR} (live={stats['live']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
