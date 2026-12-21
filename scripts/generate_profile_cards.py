#!/usr/bin/env python3
"""Generate a fluidly animated dark + light modular 3D GitHub profile card suite.

Outputs 36 SVGs (18 dark + 18 light) into assets/cards/ with:
  - Graceful bottom-to-top rise animations (cards, KPIs, bars, timeline, 3D towers)
  - Continuous smooth floating motion (portrait, chips, domain tiles, 3D mini-icons)
  - Dynamic flowing concentric Language rings (rotation + sweep + orbiting beads)
  - True 3D isometric skyline extrusion rising from floor -> exact height + breathing wave
  - Flowing aurora/data-ribbon waves, shimmer sweeps & travelling energy pulses
  - Full dark/light themes + prefers-reduced-motion accessibility

Zero external dependencies (Python stdlib only). Never fabricates stats offline.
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
DEFAULT_USER = "aadhilahamath07-pixel"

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
        "bg2": "#0C182E",
        "inner": "#10213A",
        "pill_bg": "#0A1A2F",
        "border": "#1E3B5C",
        "text": "#F1FBF8",
        "muted": "#8FAAC2",
        "subtle": "#64829E",
        "a1": "#7CFFCB",
        "a2": "#23C8F5",
        "a3": "#A78BFA",
        "a4": "#FBBF24",
        "track": "#152B44",
        "grid_line": "#23C8F5",
        "grid_op": "0.075",
        "shadow_op": "0.38",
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
        "bg2": "#F0F6FB",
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
        "grid_op": "0.05",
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
        "repo_langs": {},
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
                    if r.get("language"):
                        data["repo_langs"][nm] = str(r["language"])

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
    <stop offset="0%" stop-color="{t['a1']}" stop-opacity="0.52"/>
    <stop offset="50%" stop-color="{t['border']}"/>
    <stop offset="100%" stop-color="{t['a3']}" stop-opacity="0.46"/>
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
    <feGaussianBlur stdDeviation="3.5" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <filter id="{uid}_soft" x="-40%" y="-40%" width="180%" height="180%">
    <feGaussianBlur stdDeviation="16"/>
  </filter>
</defs>
<style>
  .m {{ font-family: ui-monospace, 'JetBrains Mono', 'Cascadia Code', Consolas, monospace; }}
  .s {{ font-family: system-ui, -apple-system, 'Segoe UI', Arial, sans-serif; }}
  .fb {{ transform-box: fill-box; transform-origin: center; }}
  @keyframes pulse {{ 0%, 100% {{ opacity: .5; }} 50% {{ opacity: 1; }} }}
  @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
  @keyframes riseUp {{
    0% {{ opacity: 0; transform: translateY(24px); }}
    100% {{ opacity: 1; transform: translateY(0); }}
  }}
  @keyframes floatY {{
    0%, 100% {{ transform: translateY(0px); }}
    50% {{ transform: translateY(-5px); }}
  }}
  @keyframes floatSoft {{
    0%, 100% {{ transform: translateY(0px); }}
    50% {{ transform: translateY(-3.2px); }}
  }}
  @keyframes floatDeep {{
    0%, 100% {{ transform: translateY(2px); }}
    50% {{ transform: translateY(-6.5px); }}
  }}
  @keyframes driftUp {{
    0% {{ transform: translateY(18px); opacity: 0; }}
    20% {{ opacity: .75; }}
    80% {{ opacity: .55; }}
    100% {{ transform: translateY(-48px); opacity: 0; }}
  }}
  @keyframes flowDash {{
    from {{ stroke-dashoffset: 0; }}
    to {{ stroke-dashoffset: -160; }}
  }}
  @keyframes growX {{
    0% {{ transform: scaleX(0); opacity: .2; }}
    100% {{ transform: scaleX(1); opacity: 1; }}
  }}
  @keyframes shimmerBorder {{
    0%, 100% {{ opacity: .45; }}
    50% {{ opacity: .95; }}
  }}
  .rise {{ animation: riseUp .95s cubic-bezier(.16,1,.3,1) both; }}
  .flt {{ animation: floatY 5.8s ease-in-out infinite; }}
  .flts {{ animation: floatSoft 6.8s ease-in-out infinite; }}
  .fltd {{ animation: floatDeep 7.2s ease-in-out infinite; }}
  .flow {{ animation: flowDash 7s linear infinite; }}
  .shb {{ animation: shimmerBorder 4.6s ease-in-out infinite; }}
  @media (prefers-reduced-motion: reduce) {{
    *, *::before, *::after {{ animation: none !important; }}
  }}
</style>
<rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="18" fill="url(#{uid}_bg)" stroke="url(#{uid}_bdr)" stroke-width="1.3"/>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="18" fill="url(#{uid}_grid)"/>
"""


def card_header(username: str, stats: dict, avatar_uri: str, theme_name: str, t: dict) -> str:
    w, h = 1280, 376
    uid = f"hdr_{theme_name}"
    live_badge = (
        f"LIVE · {stats['updated_utc']}"
        if stats.get("live") and stats.get("contributions_year") is not None
        else "AI / ML ENGINEERING"
    )
    halo_op = "0.30" if theme_name == "dark" else "0.15"
    chips = [
        ("Transformers", 0, 128, t["a1"], 0.0),
        ("Applied ML", 140, 114, t["a2"], 0.7),
        ("Local-First AI", 266, 130, t["a3"], 1.4),
        ("Python Systems", 408, 138, t["text"], 2.1),
    ]
    chips_svg = []
    for label, cx, cw, col, delay in chips:
        stroke_op = "0.55" if col != t["text"] else "0.38"
        chips_svg.append(
            f'<g transform="translate({cx} 0)">'
            f'<g class="flts" style="animation-delay:{delay:.1f}s">'
            f'<rect x="0" y="0" width="{cw}" height="29" rx="9" fill="{t["inner"]}" stroke="{col}" stroke-opacity="{stroke_op}" stroke-width="1.1"/>'
            f'<text x="{cw/2:.1f}" y="18.5" text-anchor="middle" fill="{col}">{label}</text>'
            f'</g></g>'
        )

    # Floating ambient bokeh particles drifting gracefully upward
    particles = [
        (740, 290, 2.2, t["a1"], 0.0, 6.2),
        (820, 310, 2.8, t["a2"], 1.4, 7.5),
        (890, 260, 1.8, t["a3"], 2.3, 5.8),
        (1175, 295, 2.5, t["a1"], 0.8, 6.8),
        (1210, 210, 2.0, t["a2"], 3.1, 7.1),
        (1135, 330, 1.9, t["a3"], 1.9, 6.0),
        (670, 325, 2.1, t["a1"], 2.7, 7.8),
    ]
    pts_svg = "".join(
        f'<circle cx="{px}" cy="{py}" r="{pr}" fill="{pc}" '
        f'style="animation:driftUp {dur}s ease-in-out {dly}s infinite"/>'
        for px, py, pr, pc, dly, dur in particles
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Aadhil Ahamath — AI and ML Engineering">
{base_defs(t, uid, w, h)}
<defs>
  <clipPath id="{uid}_clip"><circle cx="0" cy="0" r="88"/></clipPath>
  <radialGradient id="{uid}_halo" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="{t['a1']}" stop-opacity="{halo_op}"/>
    <stop offset="58%" stop-color="{t['a2']}" stop-opacity="0.14"/>
    <stop offset="100%" stop-color="{t['a3']}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="{uid}_vig" cx="50%" cy="50%" r="50%">
    <stop offset="68%" stop-color="{t['bg1']}" stop-opacity="0"/>
    <stop offset="100%" stop-color="{t['bg1']}" stop-opacity="0.46"/>
  </radialGradient>
</defs>

<g clip-path="url(#{uid}_cardclip)">
  <!-- Flowing animated aurora light wave ribbons -->
  <path d="M -40 305 Q 280 235 640 295 T 1320 265" fill="none" stroke="{t['a1']}" stroke-opacity="0.22" stroke-width="2" stroke-dasharray="140 90" class="flow"/>
  <path d="M -40 330 Q 340 265 720 322 T 1320 290" fill="none" stroke="{t['a2']}" stroke-opacity="0.20" stroke-width="1.6" stroke-dasharray="110 75" style="animation:flowDash 9.5s linear infinite"/>
  <path d="M -40 350 Q 420 285 820 338 T 1320 315" fill="none" stroke="{t['a3']}" stroke-opacity="0.18" stroke-width="1.4" stroke-dasharray="90 65" style="animation:flowDash 11.5s linear infinite"/>

  <!-- Subtle 3D perspective grid -->
  <g stroke="{t['a2']}" stroke-opacity="0.14" stroke-width="1" fill="none">
    <path d="M 740 374 L 930 242 L 1120 374 M 820 374 L 975 242 L 1185 374 M 900 374 L 1015 242 L 1260 374"/>
    <path d="M 790 336 H 1240 M 850 302 H 1190 M 905 272 H 1140"/>
  </g>

  <!-- Floating ambient particles -->
  {pts_svg}

  <!-- Top flowing shimmer rail -->
  <rect x="0" y="0" width="{w}" height="4" fill="url(#{uid}_acc)"/>
  <rect x="-260" y="0" width="260" height="4" fill="url(#{uid}_sheen)">
    <animateTransform attributeName="transform" type="translate" from="0 0" to="1600 0" dur="5.8s" repeatCount="indefinite"/>
  </rect>
</g>

<!-- Left Identity Column (smooth bottom-to-top staggered rise) -->
<g transform="translate(68 72)">
  <g class="rise" style="animation-delay:0.05s">
    <rect x="0" y="0" width="{max(220, len(live_badge)*7.6 + 38):.0f}" height="29" rx="14.5" fill="{t['pill_bg']}" stroke="{t['a1']}" stroke-opacity="0.46"/>
    <circle cx="16" cy="14.5" r="4" fill="{t['a1']}" style="animation:pulse 2.2s ease-in-out infinite"/>
    <text x="29" y="19" class="m" fill="{t['a1']}" font-size="11.5" font-weight="700" letter-spacing="1.1">{escape(live_badge)}</text>
  </g>

  <g class="rise" style="animation-delay:0.18s">
    <text x="0" y="98" class="s" fill="{t['text']}" font-size="56" font-weight="800" letter-spacing="0.5">AADHIL AHAMATH</text>
  </g>
  <g class="rise" style="animation-delay:0.30s">
    <text x="2" y="134" class="m" fill="{t['muted']}" font-size="18">@{escape(username)} · Building intelligent software</text>
    <rect x="2" y="158" width="470" height="2.6" rx="1.3" fill="url(#{uid}_acc)" class="shb"/>
  </g>

  <g class="rise" style="animation-delay:0.42s">
    <text x="2" y="194" class="s" fill="{t['text']}" font-size="16" font-weight="600">B.E. CSE · Artificial Intelligence &amp; Machine Learning</text>
    <text x="2" y="218" class="m" fill="{t['subtle']}" font-size="13.5">PSG College of Technology · 2025–2029</text>
  </g>

  <g transform="translate(0 242)" class="m" font-size="11.5" font-weight="600">
    {''.join(chips_svg)}
  </g>
</g>

<!-- Right Floating 3D Holographic Portrait Frame -->
<g transform="translate(1022 186)">
  <g class="fltd">
    <circle r="134" fill="url(#{uid}_halo)">
      <animate attributeName="r" values="126;142;126" dur="6.2s" repeatCount="indefinite"/>
    </circle>

    <!-- Back 3D orbital rings (behind portrait) -->
    <g transform="rotate(-18)">
      <path d="M -140 0 A 140 42 0 0 1 140 0" fill="none" stroke="{t['a3']}" stroke-width="2.4" opacity="0.55"/>
    </g>
    <g transform="rotate(24)">
      <path d="M -126 0 A 126 35 0 0 1 126 0" fill="none" stroke="{t['a2']}" stroke-width="1.8" opacity="0.42" stroke-dasharray="10 6" class="flow"/>
    </g>

    <!-- Rotating outer segmented gyro ring -->
    <g>
      <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="30s" repeatCount="indefinite"/>
      <circle r="103" fill="none" stroke="{t['a1']}" stroke-width="1.6" stroke-dasharray="22 12 4 12" opacity="0.6"/>
    </g>
    <g>
      <animateTransform attributeName="transform" type="rotate" from="360" to="0" dur="44s" repeatCount="indefinite"/>
      <circle r="112" fill="none" stroke="{t['a2']}" stroke-width="1" stroke-dasharray="6 14" opacity="0.45"/>
    </g>

    <!-- Clipped Portrait with rim glow -->
    <circle cy="6" r="91" fill="{t['shadow_col']}" opacity="{t['shadow_op']}"/>
    <circle r="92" fill="{t['bg1']}" stroke="url(#{uid}_acc)" stroke-width="3" filter="url(#{uid}_glow)"/>
    <image href="{avatar_uri}" x="-88" y="-88" width="176" height="176" preserveAspectRatio="xMidYMid slice" clip-path="url(#{uid}_clip)"/>
    <circle r="88" fill="url(#{uid}_vig)"/>
    <circle r="88" fill="none" stroke="{t['a1']}" stroke-opacity="0.75" stroke-width="1.6"/>

    <!-- Front 3D orbital rings (crossing IN FRONT of portrait border) -->
    <g transform="rotate(-18)">
      <path d="M -140 0 A 140 42 0 0 0 140 0" fill="none" stroke="{t['a1']}" stroke-width="2.6" filter="url(#{uid}_glow)"/>
      <circle r="4.6" fill="#FFFFFF" filter="url(#{uid}_glow)">
        <animateMotion dur="6.2s" repeatCount="indefinite" path="M -140 0 A 140 42 0 1 0 140 0 A 140 42 0 1 0 -140 0"/>
      </circle>
    </g>
    <g transform="rotate(24)">
      <path d="M -126 0 A 126 35 0 0 0 126 0" fill="none" stroke="{t['a2']}" stroke-width="2" opacity="0.9"/>
      <circle r="3.6" fill="{t['a3']}" filter="url(#{uid}_glow)">
        <animateMotion dur="8.4s" begin="1.2s" repeatCount="indefinite" path="M 126 0 A 126 35 0 1 0 -126 0 A 126 35 0 1 0 126 0"/>
      </circle>
    </g>

    <!-- Status beacon -->
    <circle cx="66" cy="66" r="11" fill="{t['bg1']}" stroke="{t['a1']}" stroke-width="2"/>
    <circle cx="66" cy="66" r="5" fill="{t['a1']}" style="animation:pulse 2s ease-in-out infinite"/>
  </g>
</g>
</svg>"""


def card_about(theme_name: str, t: dict) -> str:
    w, h = 1280, 298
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
        y = 106 + i * 39
        dly = 0.12 + i * 0.14
        rows_svg.append(
            f'<g class="rise" style="animation-delay:{dly:.2f}s">'
            f'<circle cx="72" cy="{y - 4}" r="6.2" fill="{t["bg1"]}" stroke="{col}" stroke-width="2.5"/>'
            f'<circle cx="72" cy="{y - 4}" r="2.5" fill="{col}" style="animation:pulse {2.8 + i*0.4:.1f}s ease-in-out {i*0.3:.1f}s infinite"/>'
            f'<text x="98" y="{y}" class="m" fill="{col}" font-size="12.5" font-weight="700">{tag}</text>'
            f'<text x="150" y="{y}" class="m" fill="{t["text"]}" font-size="14" font-weight="700">{title}</text>'
            f'<text x="342" y="{y}" class="s" fill="{t["muted"]}" font-size="13.5">{desc}</text>'
            f'<g transform="translate(1088 {y - 16})"><g class="flts" style="animation-delay:{i*0.6:.1f}s">'
            f'<rect x="0" y="0" width="142" height="22" rx="11" fill="{t["inner"]}" stroke="{col}" stroke-opacity="0.48"/>'
            f'<text x="71" y="15" text-anchor="middle" class="m" fill="{col}" font-size="10.8">{meta}</text>'
            f'</g></g></g>'
        )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="About Aadhil Ahamath as a git log">
{base_defs(t, uid, w, h)}
<g clip-path="url(#{uid}_cardclip)">
  <rect x="-260" y="0" width="260" height="3" fill="url(#{uid}_sheen)">
    <animateTransform attributeName="transform" type="translate" from="0 0" to="1600 0" dur="7.5s" repeatCount="indefinite"/>
  </rect>
</g>
<text x="48" y="48" class="m" fill="{t['a1']}" font-size="12.5" font-weight="700" letter-spacing="2">◈ SYSTEM PROFILE  /  GIT LOG --ONELINE</text>
<text x="1230" y="48" text-anchor="end" class="m" fill="{t['subtle']}" font-size="11.5">evidence-led · testable · honest</text>
<line x1="48" y1="66" x2="1232" y2="66" stroke="{t['border']}" stroke-width="1"/>
<!-- Flowing vertical commit branch rail -->
<path id="{uid}_rail" d="M 72 262 L 72 100" fill="none" stroke="url(#{uid}_acc)" stroke-width="2.4" stroke-dasharray="10 6" class="flow"/>
<circle r="4.2" fill="{t['a1']}" filter="url(#{uid}_glow)">
  <animateMotion dur="4.4s" repeatCount="indefinite"><mpath href="#{uid}_rail"/></animateMotion>
</circle>
{''.join(rows_svg)}
</svg>"""


def card_stack(theme_name: str, t: dict) -> str:
    w, h = 1280, 282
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
        for j, item in enumerate(items):
            pw = max(72, len(item) * 8.2 + 26)
            if px + pw > bw - 14:
                px = 18
                py += 40
            pills.append(
                f'<g transform="translate({px} {py})">'
                f'<g class="flts" style="animation-delay:{i*0.4 + j*0.25:.2f}s">'
                f'<rect x="0" y="2" width="{pw:.0f}" height="30" rx="8" fill="{t["shadow_col"]}" opacity="{t["shadow_op"]}"/>'
                f'<rect x="0" y="0" width="{pw:.0f}" height="30" rx="8" fill="{t["pill_bg"]}" stroke="{col}" stroke-opacity="0.48"/>'
                f'<text x="{pw/2:.1f}" y="19.5" text-anchor="middle" class="m" fill="{t["text"]}" font-size="12" font-weight="600">{item}</text>'
                f'</g></g>'
            )
            px += pw + 10
        blocks.append(
            f'<g transform="translate({x} 88)">'
            f'<g class="rise" style="animation-delay:{i*0.14:.2f}s">'
            f'<g class="flts" style="animation-delay:{i*0.8:.1f}s">'
            f'<rect x="0" y="5" width="{bw}" height="156" rx="14" fill="{t["shadow_col"]}" opacity="{t["shadow_op"]}"/>'
            f'<rect x="0" y="0" width="{bw}" height="156" rx="14" fill="{t["inner"]}" stroke="{t["border"]}" stroke-width="1.2"/>'
            f'<rect x="0" y="0" width="{bw}" height="4" rx="2" fill="{col}" class="shb"/>'
            f'<text x="18" y="34" class="m" fill="{col}" font-size="11.5" font-weight="700" letter-spacing="1.2">{label}</text>'
            f'{"".join(pills)}'
            f'</g></g></g>'
        )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Technology Toolkit">
{base_defs(t, uid, w, h)}
<g clip-path="url(#{uid}_cardclip)">
  <rect x="-260" y="0" width="260" height="3" fill="url(#{uid}_sheen)">
    <animateTransform attributeName="transform" type="translate" from="0 0" to="1600 0" dur="8.2s" repeatCount="indefinite"/>
  </rect>
</g>
<text x="44" y="48" class="m" fill="{t['a2']}" font-size="12.5" font-weight="700" letter-spacing="2">◈ TECHNOLOGY TOOLKIT</text>
<text x="1236" y="48" text-anchor="end" class="m" fill="{t['subtle']}" font-size="11.5">floating modular domains · no inflated %</text>
{''.join(blocks)}
</svg>"""


def card_stats(stats: dict, theme_name: str, t: dict) -> str:
    w, h = 628, 294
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
    tw, th, gx, gy = 178, 86, 30, 82
    for i, (label, val, col) in enumerate(items):
        r, c = divmod(i, 3)
        x = gx + c * (tw + 17)
        y = gy + r * (th + 18)
        dly = 0.08 + i * 0.12
        # Subtle bottom-to-top energy fill bar inside each KPI tile
        tiles.append(
            f'<g transform="translate({x} {y})">'
            f'<g class="rise" style="animation-delay:{dly:.2f}s">'
            f'<g class="flts" style="animation-delay:{i*0.55:.2f}s">'
            f'<rect x="0" y="3" width="{tw}" height="{th}" rx="12" fill="{t["shadow_col"]}" opacity="{t["shadow_op"]}"/>'
            f'<rect x="0" y="0" width="{tw}" height="{th}" rx="12" fill="{t["inner"]}" stroke="{t["border"]}" stroke-width="1.1"/>'
            f'<rect x="0" y="{th - 3}" width="{tw}" height="3" rx="1.5" fill="{col}" opacity="0.55">'
            f'<animate attributeName="opacity" values="0.25;0.9;0.25" dur="{3.6 + i*0.4:.1f}s" repeatCount="indefinite"/>'
            f'</rect>'
            f'<rect x="14" y="14" width="30" height="3.5" rx="1.8" fill="{col}" style="transform-origin:14px 14px;animation:growX 1.1s ease-out {dly:.2f}s both"/>'
            f'<text x="14" y="39" class="m" fill="{t["muted"]}" font-size="10.2" letter-spacing="0.9">{label}</text>'
            f'<text x="14" y="70" class="m" fill="{t["text"]}" font-size="28" font-weight="800">{escape(val)}</text>'
            f'</g></g></g>'
        )
    sub = "live via GitHub API" if stats.get("live") else "syncs on Actions"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GitHub Stats">
{base_defs(t, uid, w, h)}
<g clip-path="url(#{uid}_cardclip)">
  <rect x="-180" y="0" width="180" height="3" fill="url(#{uid}_sheen)">
    <animateTransform attributeName="transform" type="translate" from="0 0" to="900 0" dur="6.4s" repeatCount="indefinite"/>
  </rect>
</g>
<text x="30" y="44" class="m" fill="{t['a1']}" font-size="12" font-weight="700" letter-spacing="1.8">◈ GITHUB SIGNAL</text>
<text x="598" y="44" text-anchor="end" class="m" fill="{t['subtle']}" font-size="10.8">{escape(sub)}</text>
{''.join(tiles)}
</svg>"""


def card_languages(stats: dict, theme_name: str, t: dict) -> str:
    w, h = 628, 294
    uid = f"lng_{theme_name}"
    langs = stats["languages"][:5]
    has_pct = any(p is not None for _, p in langs)
    lmap = t["lang_map"]
    radii = [80, 64, 49, 34, 21]
    fallback = [0.68, 0.48, 0.36, 0.25, 0.14]
    rot_durs = [24, 30, 36, 42, 48]

    rings = []
    bars = []
    for i, (name, pct) in enumerate(langs):
        col = lmap.get(name, t["a2"])
        rad = radii[i]
        circ = 2 * math.pi * rad
        frac = max(0.06, min(0.95, (pct / 100.0) if pct is not None else fallback[i]))
        dash = circ * frac
        gap = circ - dash
        a_from, a_to = ("0", "360") if i % 2 == 0 else ("360", "0")
        dur = rot_durs[i]

        # Dynamic flowing concentric circle + orbiting glowing bead!
        rings.append(f'<circle r="{rad}" fill="none" stroke="{t["track"]}" stroke-width="7.5"/>')
        rings.append(
            f'<g>'
            f'<animateTransform attributeName="transform" type="rotate" from="{a_from}" to="{a_to}" dur="{dur}s" repeatCount="indefinite"/>'
            f'<circle r="{rad}" fill="none" stroke="{col}" stroke-width="8" stroke-linecap="round" '
            f'stroke-dasharray="{dash:.1f} {gap:.1f}">'
            f'<animate attributeName="stroke-dashoffset" values="{circ:.1f};0" dur="1.8s" begin="{i*0.18:.2f}s" fill="freeze"/>'
            f'<animate attributeName="opacity" values="0.78;1;0.78" dur="{3.4 + i*0.5:.1f}s" repeatCount="indefinite"/>'
            f'</circle>'
            # Orbiting glowing bead at the leading tip of each rotating arc
            f'<circle cx="{rad}" cy="0" r="{3.6 if i < 3 else 2.8}" fill="{col}" filter="url(#{uid}_glow)"/>'
            f'</g>'
        )

        disp = SHORT_LANG.get(name, name)
        pct_txt = f"{pct:.1f}%" if pct is not None else "—"
        by = 90 + i * 37
        bw_val = max(12.0, 298.0 * frac)
        dly = 0.1 + i * 0.14
        bars.append(
            f'<g class="rise" style="animation-delay:{dly:.2f}s">'
            f'<circle cx="294" cy="{by + 6}" r="4.5" fill="{col}" style="animation:pulse {2.6 + i*0.35:.1f}s ease-in-out infinite"/>'
            f'<text x="308" y="{by + 10}" class="m" fill="{t["text"]}" font-size="12.5" font-weight="600">{escape(disp)}</text>'
            f'<text x="594" y="{by + 10}" text-anchor="end" class="m" fill="{t["muted"]}" font-size="12">{pct_txt}</text>'
            f'<rect x="294" y="{by + 18}" width="300" height="6.5" rx="3.2" fill="{t["track"]}"/>'
            f'<clipPath id="{uid}_bc{i}"><rect x="294" y="{by + 18}" width="{bw_val:.1f}" height="6.5" rx="3.2"/></clipPath>'
            f'<rect x="294" y="{by + 18}" width="0" height="6.5" rx="3.2" fill="{col}">'
            f'<animate attributeName="width" from="0" to="{bw_val:.1f}" dur="1.4s" begin="{dly:.2f}s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.16 1 0.3 1"/>'
            f'</rect>'
            f'<g clip-path="url(#{uid}_bc{i})">'
            f'<rect x="220" y="{by + 18}" width="72" height="6.5" fill="url(#{uid}_sheen)">'
            f'<animateTransform attributeName="transform" type="translate" from="0 0" to="430 0" dur="{3.8 + i*0.6:.1f}s" repeatCount="indefinite"/>'
            f'</rect></g></g>'
        )

    sub = "owned repos · dynamic byte %" if has_pct else "dynamic rings · no invented %"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Language Breakdown">
{base_defs(t, uid, w, h)}
<g clip-path="url(#{uid}_cardclip)">
  <rect x="-180" y="0" width="180" height="3" fill="url(#{uid}_sheen)">
    <animateTransform attributeName="transform" type="translate" from="0 0" to="900 0" dur="6.8s" repeatCount="indefinite"/>
  </rect>
</g>
<text x="30" y="44" class="m" fill="{t['a2']}" font-size="12" font-weight="700" letter-spacing="1.8">◈ LANGUAGES</text>
<text x="598" y="44" text-anchor="end" class="m" fill="{t['subtle']}" font-size="10.8">{escape(sub)}</text>
<g transform="translate(148 168)">
  <circle r="92" fill="none" stroke="{t['a1']}" stroke-opacity="0.18" stroke-dasharray="4 10">
    <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="55s" repeatCount="indefinite"/>
  </circle>
  {''.join(rings)}
  <circle r="7" fill="{t['a1']}" style="animation:pulse 2.4s ease-in-out infinite"/>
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
    w, h = 1280, 400
    uid = f"sky_{theme_name}"
    grid = stats["grid"]
    rows = len(grid)
    cols = len(grid[0]) if rows else 0

    ox, oy = 708.0, 166.0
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
    for idx, (r, c) in enumerate(cells):
        v = grid[r][c]
        bh = 4.5 if v <= 0.001 else (10.0 + v * max_h)
        cx, cy = iso(c, r, 0)
        ct, cl, cr, cg = bar_shade(v, t)
        lf, rf, tf = bar_polys(cx, cy, bw, bd, bh)

        if v > 0.001:
            # True geometric bottom-to-top extrusion + gentle living wave breathe!
            lf0, rf0, tf0 = bar_polys(cx, cy, bw, bd, 2.0)
            bh_hi = min(max_h + 14.0, bh * 1.10)
            bh_lo = max(8.0, bh * 0.90)
            lf_hi, rf_hi, tf_hi = bar_polys(cx, cy, bw, bd, bh_hi)
            lf_lo, rf_lo, tf_lo = bar_polys(cx, cy, bw, bd, bh_lo)
            dly = 0.08 + (c * 0.065) + (r * 0.04)
            rid = f"{uid}_r{idx}"
            b_dur = 4.8 + ((c + r) % 4) * 0.7

            cap = (
                f'<polygon points="{tf0}" fill="none" stroke="{cg}" stroke-width="0.9" opacity="0.88">'
                f'<animate id="{rid}c" attributeName="points" from="{tf0}" to="{tf}" begin="{dly:.2f}s" dur="1.15s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.16 1 0.3 1"/>'
                f'<animate attributeName="points" values="{tf};{tf_hi};{tf_lo};{tf}" begin="{rid}c.end" dur="{b_dur:.1f}s" repeatCount="indefinite" calcMode="spline" keyTimes="0;0.33;0.66;1" keySplines="0.42 0 0.58 1;0.42 0 0.58 1;0.42 0 0.58 1"/>'
                f'</polygon>'
                if v >= 0.55
                else ""
            )
            bars.append(
                f'<polygon points="{lf0}" fill="{cl}" stroke="{t["iso_stroke"]}" stroke-width="0.45">'
                f'<animate id="{rid}l" attributeName="points" from="{lf0}" to="{lf}" begin="{dly:.2f}s" dur="1.15s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.16 1 0.3 1"/>'
                f'<animate attributeName="points" values="{lf};{lf_hi};{lf_lo};{lf}" begin="{rid}l.end" dur="{b_dur:.1f}s" repeatCount="indefinite" calcMode="spline" keyTimes="0;0.33;0.66;1" keySplines="0.42 0 0.58 1;0.42 0 0.58 1;0.42 0 0.58 1"/>'
                f'</polygon>'
                f'<polygon points="{rf0}" fill="{cr}" stroke="{t["iso_stroke"]}" stroke-width="0.45">'
                f'<animate id="{rid}r" attributeName="points" from="{rf0}" to="{rf}" begin="{dly:.2f}s" dur="1.15s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.16 1 0.3 1"/>'
                f'<animate attributeName="points" values="{rf};{rf_hi};{rf_lo};{rf}" begin="{rid}r.end" dur="{b_dur:.1f}s" repeatCount="indefinite" calcMode="spline" keyTimes="0;0.33;0.66;1" keySplines="0.42 0 0.58 1;0.42 0 0.58 1;0.42 0 0.58 1"/>'
                f'</polygon>'
                f'<polygon points="{tf0}" fill="{ct}" stroke="{t["iso_stroke"]}" stroke-width="0.4">'
                f'<animate id="{rid}t" attributeName="points" from="{tf0}" to="{tf}" begin="{dly:.2f}s" dur="1.15s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.16 1 0.3 1"/>'
                f'<animate attributeName="points" values="{tf};{tf_hi};{tf_lo};{tf}" begin="{rid}t.end" dur="{b_dur:.1f}s" repeatCount="indefinite" calcMode="spline" keyTimes="0;0.33;0.66;1" keySplines="0.42 0 0.58 1;0.42 0 0.58 1;0.42 0 0.58 1"/>'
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
    sub = "14 weeks · 98 real days · bottom-to-top animated skyline" if stats.get("contributions_year") is not None else "illustrative animated skyline · real data via Actions"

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
        ky = 122 + rr * 118
        dly = 0.08 + i * 0.14
        kpi_svg.append(
            f'<g transform="translate({kx} {ky})">'
            f'<g class="rise" style="animation-delay:{dly:.2f}s">'
            f'<g class="flts" style="animation-delay:{i*0.65:.2f}s">'
            f'<rect x="0" y="3" width="180" height="92" rx="13" fill="{t["shadow_col"]}" opacity="{t["shadow_op"]}"/>'
            f'<rect x="0" y="0" width="180" height="92" rx="13" fill="{t["inner"]}" stroke="{t["border"]}" stroke-width="1.1"/>'
            f'<rect x="16" y="16" width="34" height="3.5" rx="1.75" fill="{col}" style="transform-origin:16px 16px;animation:growX 1.1s ease-out {dly:.2f}s both"/>'
            f'<text x="16" y="40" class="m" fill="{t["muted"]}" font-size="10.2" letter-spacing="0.8">{lbl}</text>'
            f'<text x="16" y="75" class="m" fill="{t["text"]}" font-size="30" font-weight="800">{escape(val)}</text>'
            f'</g></g></g>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="3D Contribution Skyline and Streak">
{base_defs(t, uid, w, h)}
<g clip-path="url(#{uid}_cardclip)">
  <!-- Flowing neon wave passing behind the isometric floor -->
  <path d="M 380 356 Q 660 288 940 342 T 1310 302" fill="none" stroke="{t['a1']}" stroke-opacity="0.22" stroke-width="2" stroke-dasharray="120 75" class="flow"/>
  <path d="M 410 378 Q 700 315 980 364 T 1310 330" fill="none" stroke="{t['a2']}" stroke-opacity="0.18" stroke-width="1.5" stroke-dasharray="95 65" style="animation:flowDash 9.5s linear infinite"/>
  <rect x="-260" y="0" width="260" height="3" fill="url(#{uid}_sheen)">
    <animateTransform attributeName="transform" type="translate" from="0 0" to="1600 0" dur="7s" repeatCount="indefinite"/>
  </rect>
</g>
<text x="44" y="48" class="m" fill="{t['a1']}" font-size="12.5" font-weight="700" letter-spacing="2">◈ 3D CONTRIBUTION SKYLINE &amp; STREAK</text>
<text x="1236" y="48" text-anchor="end" class="m" fill="{t['subtle']}" font-size="11.2">{escape(sub)}</text>
<line x1="44" y1="68" x2="1236" y2="68" stroke="{t['border']}" stroke-width="1"/>
{''.join(kpi_svg)}
<g stroke="{t['a2']}" stroke-opacity="0.2" stroke-width="0.9">{''.join(flines)}</g>
<g>{''.join(bars)}</g>
</svg>"""


def card_projects_heading(theme_name: str, t: dict) -> str:
    w, h = 1280, 74
    uid = f"ph_{theme_name}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Featured Builds">
{base_defs(t, uid, w, h)}
<g clip-path="url(#{uid}_cardclip)">
  <text x="44" y="43" class="m" fill="{t['a1']}" font-size="15" font-weight="700" letter-spacing="2.4">◈ FEATURED BUILDS</text>
  <rect x="278" y="36" width="760" height="2.4" rx="1.2" fill="url(#{uid}_acc)" opacity="0.5"/>
  <circle cx="278" cy="37.2" r="4.5" fill="{t['a1']}" filter="url(#{uid}_glow)">
    <animate attributeName="cx" values="278;1038;278" dur="7.5s" repeatCount="indefinite" calcMode="spline" keyTimes="0;0.5;1" keySplines="0.42 0 0.58 1;0.42 0 0.58 1"/>
  </circle>
  <text x="1236" y="43" text-anchor="end" class="m" fill="{t['subtle']}" font-size="11.5">click any card to open repo →</text>
</g>
</svg>"""


def mini_iso_icon(kind: str, col: str, delay: float, t: dict) -> str:
    if kind == "layers":
        inner = (
            f'<polygon points="0,12 24,0 48,12 24,24" fill="{col}" fill-opacity="0.22" stroke="{col}" stroke-width="1.3"/>'
            f'<polygon points="0,2 24,-10 48,2 24,14" fill="{col}" fill-opacity="0.34" stroke="{col}" stroke-width="1.3"/>'
            f'<polygon points="0,-8 24,-20 48,-8 24,4" fill="{col}" fill-opacity="0.52" stroke="{col}" stroke-width="1.4"/>'
        )
        pos = "translate(558 58)"
    elif kind == "box":
        inner = (
            f'<polygon points="24,-20 46,-8 46,16 24,28 2,16 2,-8" fill="{col}" fill-opacity="0.18" stroke="{col}" stroke-width="1.4"/>'
            f'<path d="M2,-8 L24,4 L46,-8 M24,4 L24,28" fill="none" stroke="{col}" stroke-width="1.3"/>'
        )
        pos = "translate(558 58)"
    elif kind == "hub":
        inner = (
            f'<g><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="18s" repeatCount="indefinite"/>'
            f'<circle r="24" fill="none" stroke="{col}" stroke-opacity="0.45" stroke-dasharray="5 5"/>'
            f'<circle cx="24" cy="0" r="3.2" fill="{col}"/>'
            f'<circle cx="-12" cy="20" r="2.8" fill="{col}"/>'
            f'<circle cx="-12" cy="-20" r="2.5" fill="{col}"/></g>'
            f'<polygon points="0,-11 10,-5 10,5 0,11 -10,5 -10,-5" fill="{col}" fill-opacity="0.52" stroke="{col}" stroke-width="1.4"/>'
        )
        pos = "translate(582 58)"
    elif kind == "prism":
        inner = (
            f'<polygon points="0,12 24,0 48,12 24,24" fill="{col}" fill-opacity="0.2" stroke="{col}" stroke-width="1.2"/>'
            f'<rect x="14" y="-8" width="8" height="18" rx="1.5" fill="{col}" fill-opacity="0.65">'
            f'<animate attributeName="height" values="10;22;14;10" dur="4.2s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="0;-12;-4;0" dur="4.2s" repeatCount="indefinite"/></rect>'
            f'<rect x="26" y="-18" width="8" height="28" rx="1.5" fill="{col}" fill-opacity="0.88">'
            f'<animate attributeName="height" values="28;16;30;28" dur="4.8s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="-18;-6;-20;-18" dur="4.8s" repeatCount="indefinite"/></rect>'
        )
        pos = "translate(558 58)"
    elif kind == "chip":
        inner = (
            f'<polygon points="24,-14 44,-3 44,12 24,23 4,12 4,-3" fill="{col}" fill-opacity="0.3" stroke="{col}" stroke-width="1.4"/>'
            f'<path d="M4,-3 L24,8 L44,-3 M24,8 L24,23" fill="none" stroke="{col}" stroke-width="1.2"/>'
        )
        pos = "translate(558 58)"
    else:
        inner = (
            f'<g fill="{col}" fill-opacity="0.48" stroke="{col}" stroke-width="1.1">'
            f'<rect x="0" y="0" width="14" height="14" rx="3"/><rect x="20" y="0" width="14" height="14" rx="3"/>'
            f'<rect x="0" y="20" width="14" height="14" rx="3"/><rect x="20" y="20" width="14" height="14" rx="3"/></g>'
        )
        pos = "translate(560 44)"
    return f'<g transform="{pos}"><g class="flt" style="animation-delay:{delay:.2f}s">{inner}</g></g>'


def card_project(idx: int, proj: dict, theme_name: str, t: dict) -> str:
    w, h = 628, 218
    uid = f"prj{idx}_{theme_name}"
    col = proj["color"]
    tags_svg = []
    tx = 186 if proj["lang"] else 28
    for tg in proj["tags"]:
        tw = max(56, len(tg) * 7.2 + 22)
        tags_svg.append(
            f'<rect x="{tx}" y="162" width="{tw:.0f}" height="26" rx="7" fill="{t["inner"]}" stroke="{t["border"]}"/>'
            f'<text x="{tx + tw/2:.1f}" y="179" text-anchor="middle" class="m" fill="{t["muted"]}" font-size="11">{escape(tg)}</text>'
        )
        tx += tw + 9

    star_txt = f"★ {proj['stars']}" if proj.get("stars") is not None and proj["stars"] > 0 else proj.get("badge", "")
    star_svg = (
        f'<text x="598" y="179" text-anchor="end" class="m" fill="{col}" font-size="11.5" font-weight="700">{escape(star_txt)}</text>'
        if star_txt
        else ""
    )
    lang_svg = (
        f'<circle cx="36" cy="175" r="5" fill="{col}" style="animation:pulse {2.8 + idx*0.3:.1f}s ease-in-out infinite"/>'
        f'<text x="49" y="179" class="m" fill="{t["text"]}" font-size="12" font-weight="600">{escape(proj["lang"])}</text>'
        if proj["lang"]
        else ""
    )
    dly = (idx - 1) * 0.14

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(proj['title'])}">
{base_defs(t, uid, w, h)}
<g clip-path="url(#{uid}_cardclip)">
  <rect x="0" y="0" width="{w}" height="4" fill="{col}" class="shb"/>
  <rect x="-180" y="0" width="180" height="4" fill="url(#{uid}_sheen)">
    <animateTransform attributeName="transform" type="translate" from="0 0" to="900 0" dur="{5.4 + idx*0.6:.1f}s" begin="{dly:.2f}s" repeatCount="indefinite"/>
  </rect>
</g>
<g class="rise" style="animation-delay:{dly:.2f}s">
  <text x="28" y="42" class="m" fill="{col}" font-size="11" font-weight="700" letter-spacing="1.4">{escape(proj['num'])}</text>
  <text x="28" y="75" class="m" fill="{t['text']}" font-size="22" font-weight="800">{escape(proj['title'])}</text>
  <text x="28" y="110" class="s" fill="{t['muted']}" font-size="13.8">{escape(proj['line1'])}</text>
  <text x="28" y="131" class="s" fill="{t['muted']}" font-size="13.8">{escape(proj['line2'])}</text>
  {mini_iso_icon(proj['icon'], col, idx * 0.7, t)}
  <line x1="28" y1="149" x2="600" y2="149" stroke="{t['border']}" stroke-width="1" opacity="0.65"/>
  <circle cx="28" cy="149" r="2.6" fill="{col}" filter="url(#{uid}_glow)">
    <animate attributeName="cx" values="28;600" dur="{6.2 + idx*0.5:.1f}s" begin="{dly:.2f}s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.1;0.9;1" dur="{6.2 + idx*0.5:.1f}s" begin="{dly:.2f}s" repeatCount="indefinite"/>
  </circle>
  {lang_svg}
  {''.join(tags_svg)}
  {star_svg}
</g>
</svg>"""


def card_link(key: str, title: str, handle: str, col: str, glyph: str, idx: int, theme_name: str, t: dict) -> str:
    w, h = 302, 104
    uid = f"lnk_{key}_{theme_name}"
    dly = idx * 0.55
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}: {escape(handle)}">
{base_defs(t, uid, w, h)}
<g clip-path="url(#{uid}_cardclip)">
  <rect x="-120" y="0" width="120" height="{h}" fill="url(#{uid}_sheen)" opacity="0.45">
    <animateTransform attributeName="transform" type="translate" from="0 0" to="520 0" dur="{6.5 + idx*0.7:.1f}s" begin="{dly:.2f}s" repeatCount="indefinite"/>
  </rect>
</g>
<g transform="translate(20 25)">
  <g class="flts" style="animation-delay:{dly:.2f}s">
    <rect x="0" y="0" width="52" height="52" rx="13" fill="{t['inner']}" stroke="{col}" stroke-opacity="0.55"/>
    <g transform="translate(26 26)" stroke="{col}" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{glyph}</g>
  </g>
</g>
<text x="88" y="47" class="m" fill="{t['text']}" font-size="15.5" font-weight="700">{escape(title)}</text>
<text x="88" y="69" class="m" fill="{t['muted']}" font-size="11.5">{escape(handle)}</text>
<text x="278" y="57" text-anchor="end" class="m" fill="{col}" font-size="16" style="animation:floatSoft 3.8s ease-in-out {dly:.2f}s infinite">↗</text>
</svg>"""


def card_footer(theme_name: str, t: dict) -> str:
    w, h = 1280, 126
    uid = f"ftr_{theme_name}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="git push origin main">
{base_defs(t, uid, w, h)}
<g clip-path="url(#{uid}_cardclip)">
  <path d="M -30 96 Q 320 62 640 94 T 1310 82" fill="none" stroke="{t['a1']}" stroke-opacity="0.24" stroke-width="1.8" stroke-dasharray="110 70" class="flow"/>
  <path d="M -30 112 Q 380 82 760 108 T 1310 98" fill="none" stroke="{t['a2']}" stroke-opacity="0.18" stroke-width="1.4" stroke-dasharray="90 65" style="animation:flowDash 9.5s linear infinite"/>
  <rect x="0" y="{h - 4}" width="{w}" height="4" fill="url(#{uid}_acc)"/>
  <rect x="-260" y="{h - 4}" width="260" height="4" fill="url(#{uid}_sheen)">
    <animateTransform attributeName="transform" type="translate" from="0 0" to="1600 0" dur="5.2s" repeatCount="indefinite"/>
  </rect>
</g>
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
    parser = argparse.ArgumentParser(description="Generate fluidly animated dark/light SVG profile cards.")
    parser.add_argument("--username", default=os.environ.get("GITHUB_USERNAME", DEFAULT_USER))
    parser.add_argument("--avatar", type=Path, default=AVATAR_PATH)
    parser.add_argument("--preview", action="store_true", help="Skip API calls and render honest placeholders.")
    args = parser.parse_args()

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    avatar_uri = load_avatar_uri(args.avatar)

    if args.preview:
        stats = {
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
            "repo_langs": {},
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
        write_card(f"about-{theme_name}.svg", card_about(theme_name, t)); count += 1
        write_card(f"stack-{theme_name}.svg", card_stack(theme_name, t)); count += 1
        write_card(f"stats-{theme_name}.svg", card_stats(stats, theme_name, t)); count += 1
        write_card(f"languages-{theme_name}.svg", card_languages(stats, theme_name, t)); count += 1
        write_card(f"streak-{theme_name}.svg", card_streak_skyline(stats, theme_name, t)); count += 1
        write_card(f"projects-heading-{theme_name}.svg", card_projects_heading(theme_name, t)); count += 1
        for i, proj in enumerate(build_projects(stats, t), start=1):
            write_card(f"project-{i}-{theme_name}.svg", card_project(i, proj, theme_name, t)); count += 1
        for li, (key, title, handle, cfn, glyph) in enumerate(link_defs):
            write_card(f"link-{key}-{theme_name}.svg", card_link(key, title, handle, cfn(t), glyph, li, theme_name, t)); count += 1
        write_card(f"footer-{theme_name}.svg", card_footer(theme_name, t)); count += 1

    print(f"Generated {count} animated SVG cards in {OUT_DIR} (live={stats['live']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
