#!/usr/bin/env python3
"""Generate an animated 3D isometric GitHub Command Center SVG.

Uses only the Python standard library so GitHub Actions can run it in seconds
with zero extra installs. Embeds assets/avatar.jpg as a base64 data URI so
the avatar renders reliably through GitHub's Camo image proxy.

When GITHUB_TOKEN is available and network access works, it populates real:
  - Yearly contribution count & active days (GraphQL contributionCalendar)
  - 12-week x 7-day 3D isometric commit skyline (84 real days)
  - Public repository count & owned repo star total (REST API)
  - Top 4 programming languages with exact byte percentages (REST API)

Without a token or network (--preview), it never fabricates numbers — it
renders honest API-sync labels and an illustrative skyline shape clearly marked
as pending the first GitHub Actions sync.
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
DEFAULT_OUT = ROOT / "assets" / "github-command-center.svg"
DEFAULT_USER = "aadhilahamath07-pixel"

LANG_COLORS = {
    "Python": "#7CFFCB",
    "JavaScript": "#FBBF24",
    "TypeScript": "#38BDF8",
    "C": "#23C8F5",
    "C++": "#60A5FA",
    "Java": "#A78BFA",
    "HTML": "#FB923C",
    "CSS": "#818CF8",
    "Jupyter Notebook": "#F59E0B",
    "Shell": "#5EEAD4",
}
FALLBACK_PALETTE = ["#7CFFCB", "#FBBF24", "#23C8F5", "#A78BFA"]

# Deterministic illustrative 7x12 wave used only when live data isn't available
PREVIEW_GRID = [
    [0.14, 0.22, 0.34, 0.28, 0.20, 0.32, 0.50, 0.42, 0.26, 0.38, 0.58, 0.44],
    [0.20, 0.38, 0.54, 0.34, 0.28, 0.48, 0.72, 0.60, 0.34, 0.48, 0.80, 0.62],
    [0.28, 0.48, 0.78, 0.46, 0.36, 0.64, 0.94, 0.74, 0.44, 0.62, 0.76, 0.78],
    [0.24, 0.42, 0.62, 0.68, 0.44, 0.52, 0.70, 0.86, 0.56, 0.46, 0.64, 0.68],
    [0.18, 0.30, 0.44, 0.40, 0.32, 0.38, 0.54, 0.60, 0.40, 0.34, 0.46, 0.50],
    [0.14, 0.24, 0.36, 0.30, 0.24, 0.30, 0.44, 0.48, 0.32, 0.28, 0.38, 0.34],
    [0.10, 0.18, 0.26, 0.22, 0.16, 0.22, 0.34, 0.36, 0.24, 0.22, 0.30, 0.26],
]


def http_json(url: str, token: str | None = None, payload: dict | None = None) -> dict | list:
    headers = {
        "User-Agent": "aadhilahamath07-pixel-command-center",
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


def fetch_github_data(username: str, token: str | None) -> dict:
    """Fetch real public GitHub profile stats, languages, and 12-week skyline."""
    result: dict = {
        "live": False,
        "contributions_year": None,
        "public_repos": None,
        "total_stars": None,
        "active_days_84": None,
        "max_day_count": None,
        "grid": PREVIEW_GRID,
        "languages": [
            ("Python", None, "#7CFFCB"),
            ("JavaScript", None, "#FBBF24"),
            ("C", None, "#23C8F5"),
            ("Java", None, "#A78BFA"),
        ],
        "updated_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    }

    # 1. REST profile & owned repos
    try:
        user = http_json(f"https://api.github.com/users/{username}", token)
        if isinstance(user, dict):
            result["public_repos"] = user.get("public_repos")

        repos = http_json(
            f"https://api.github.com/users/{username}/repos?per_page=100&type=owner&sort=pushed",
            token,
        )
        if isinstance(repos, list):
            owned = [r for r in repos if not r.get("fork")]
            result["total_stars"] = sum(int(r.get("stargazers_count", 0)) for r in owned)

            lang_totals: dict[str, int] = {}
            for repo in owned[:30]:
                lang_url = repo.get("languages_url")
                if not lang_url:
                    continue
                try:
                    langs = http_json(lang_url, token)
                    if isinstance(langs, dict):
                        for name, bcount in langs.items():
                            lang_totals[name] = lang_totals.get(name, 0) + int(bcount)
                except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
                    continue

            total_bytes = sum(lang_totals.values())
            if total_bytes > 0:
                top = sorted(lang_totals.items(), key=lambda kv: kv[1], reverse=True)[:4]
                result["languages"] = [
                    (
                        name,
                        round(bcount * 100.0 / total_bytes, 1),
                        LANG_COLORS.get(name, FALLBACK_PALETTE[i % len(FALLBACK_PALETTE)]),
                    )
                    for i, (name, bcount) in enumerate(top)
                ]
                result["live"] = True
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        print(f"[warn] REST API fetch failed: {exc}", file=sys.stderr)

    # 2. GraphQL contribution calendar (requires GITHUB_TOKEN)
    if token:
        query = """
        query($login: String!) {
          user(login: $login) {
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
            cal = (
                gql.get("data", {})
                .get("user", {})
                .get("contributionsCollection", {})
                .get("contributionCalendar")
            )
            if cal and cal.get("weeks"):
                result["contributions_year"] = int(cal["totalContributions"])
                weeks = cal["weeks"][-12:]
                raw_counts: list[list[int]] = [[0] * len(weeks) for _ in range(7)]
                flat_counts: list[int] = []
                for c_idx, week in enumerate(weeks):
                    days = week.get("contributionDays", [])
                    for r_idx, day in enumerate(days[:7]):
                        cnt = int(day.get("contributionCount", 0))
                        raw_counts[r_idx][c_idx] = cnt
                        flat_counts.append(cnt)

                max_cnt = max(flat_counts) if flat_counts else 0
                result["max_day_count"] = max_cnt
                result["active_days_84"] = sum(1 for x in flat_counts if x > 0)
                if max_cnt > 0:
                    # Slight sqrt curve keeps single-commit days visible beside peak days
                    norm_grid = [
                        [
                            0.0 if cnt == 0 else min(1.0, 0.14 + 0.86 * math.sqrt(cnt / max_cnt))
                            for cnt in row
                        ]
                        for row in raw_counts
                    ]
                else:
                    norm_grid = [[0.0 for _ in row] for row in raw_counts]
                result["grid"] = norm_grid
                result["live"] = True
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            print(f"[warn] GraphQL fetch failed: {exc}", file=sys.stderr)

    return result


def load_avatar_data_uri(path: Path) -> str:
    if not path.exists():
        raise FileNotFoundError(f"Avatar image not found: {path}")
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/jpeg;base64,{b64}"


def shade_for(v: float) -> tuple[str, str, str, str]:
    if v <= 0.001:
        return ("#0D2434", "#081926", "#06131E", "#123447")
    if v >= 0.78:
        return ("#99FFE0", "#11C9B0", "#0A7F8D", "#7CFFCB")
    if v >= 0.52:
        return ("#57F2D0", "#0CA69A", "#096173", "#23C8F5")
    if v >= 0.28:
        return ("#24B8B0", "#0A747D", "#084558", "#0E9EB0")
    return ("#126B7A", "#0A4656", "#072B3A", "#0B5B6B")


def render_svg(username: str, stats: dict, avatar_uri: str) -> str:
    live = bool(stats.get("live"))
    grid: list[list[float]] = stats["grid"]
    rows = len(grid)
    cols = len(grid[0]) if rows else 0

    # Isometric projection centered in Center Hero panel (x: 338..898, y: 80..452)
    ox, oy = 568.0, 232.0
    dx, dy = 20.0, 11.5
    rx, ry = -20.0, 11.5
    bar_w, bar_d = 15.2, 8.8
    max_h = 118.0

    def iso(c: float, r: float, z: float = 0.0) -> tuple[float, float]:
        return (ox + c * dx + r * rx, oy + c * dy + r * ry - z)

    floor_lines: list[str] = []
    for c in range(cols + 1):
        x1, y1 = iso(c - 0.5, -0.5, 0)
        x2, y2 = iso(c - 0.5, rows - 0.5, 0)
        floor_lines.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"/>')
    for r in range(rows + 1):
        x1, y1 = iso(-0.5, r - 0.5, 0)
        x2, y2 = iso(cols - 0.5, r - 0.5, 0)
        floor_lines.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"/>')

    # Painter's algorithm sort: strictly increasing (r + c, r)
    cells = sorted(((r, c) for r in range(rows) for c in range(cols)), key=lambda rc: (rc[0] + rc[1], rc[0]))
    bars: list[str] = []
    for r, c in cells:
        v = grid[r][c]
        h = 4.5 if v <= 0.001 else (10.0 + v * max_h)
        cx, cy = iso(c, r, 0)
        top_p = (cx, cy - bar_d)
        right_p = (cx + bar_w, cy)
        bot_p = (cx, cy + bar_d)
        left_p = (cx - bar_w, cy)

        c_top, c_left, c_right, c_glow = shade_for(v)
        delay = (c * 0.16 + r * 0.21) % 3.2
        peak_anim = ""
        if v >= 0.72:
            peak_anim = (
                f'<animate attributeName="opacity" values="0.88;1;0.88" '
                f'dur="{2.8 + (c % 3) * 0.6:.1f}s" begin="{delay:.1f}s" repeatCount="indefinite"/>'
            )

        lf = (
            f"{left_p[0]:.1f},{left_p[1]:.1f} {bot_p[0]:.1f},{bot_p[1]:.1f} "
            f"{bot_p[0]:.1f},{bot_p[1]-h:.1f} {left_p[0]:.1f},{left_p[1]-h:.1f}"
        )
        rf = (
            f"{bot_p[0]:.1f},{bot_p[1]:.1f} {right_p[0]:.1f},{right_p[1]:.1f} "
            f"{right_p[0]:.1f},{right_p[1]-h:.1f} {bot_p[0]:.1f},{bot_p[1]-h:.1f}"
        )
        tf = (
            f"{top_p[0]:.1f},{top_p[1]-h:.1f} {right_p[0]:.1f},{right_p[1]-h:.1f} "
            f"{bot_p[0]:.1f},{bot_p[1]-h:.1f} {left_p[0]:.1f},{left_p[1]-h:.1f}"
        )
        glow_cap = ""
        if v >= 0.68:
            glow_cap = f'<polygon points="{tf}" fill="none" stroke="{c_glow}" stroke-width="0.9" opacity="0.85"/>'
        bars.append(
            f"<g>{peak_anim}"
            f'<polygon points="{lf}" fill="{c_left}" stroke="#04101B" stroke-width="0.45"/>'
            f'<polygon points="{rf}" fill="{c_right}" stroke="#04101B" stroke-width="0.45"/>'
            f'<polygon points="{tf}" fill="{c_top}" stroke="#04101B" stroke-width="0.4"/>'
            f"{glow_cap}</g>"
        )

    # Wireframe globe
    gx, gy, gr = 1085, 512, 86
    globe_paths: list[str] = []
    for lat_deg in (-55, -28, 0, 28, 55):
        lat = math.radians(lat_deg)
        ry_lat = gr * math.cos(lat)
        cy_lat = gy - gr * math.sin(lat)
        el_ry = ry_lat * 0.28
        op = "0.42" if lat_deg == 0 else "0.22"
        col = "#7CFFCB" if lat_deg == 0 else "#23C8F5"
        globe_paths.append(
            f'<ellipse cx="{gx}" cy="{cy_lat:.1f}" rx="{ry_lat:.1f}" ry="{el_ry:.1f}" '
            f'fill="none" stroke="{col}" stroke-width="1" opacity="{op}"/>'
        )
    for lon_deg in (0, 30, 60, 90, 120, 150):
        rx_lon = abs(gr * math.sin(math.radians(lon_deg)))
        if rx_lon < 2:
            globe_paths.append(
                f'<line x1="{gx}" y1="{gy-gr}" x2="{gx}" y2="{gy+gr}" '
                f'stroke="#23C8F5" stroke-width="0.9" opacity="0.22"/>'
            )
        else:
            globe_paths.append(
                f'<ellipse cx="{gx}" cy="{gy}" rx="{rx_lon:.1f}" ry="{gr}" '
                f'fill="none" stroke="#23C8F5" stroke-width="0.9" opacity="0.22"/>'
            )

    # Dynamic metrics (never fabricated!)
    commits_val = (
        f"{stats['contributions_year']:,}"
        if stats.get("contributions_year") is not None
        else "LIVE API"
    )
    commits_sub = (
        f"{stats['active_days_84']} active / 84d"
        if stats.get("active_days_84") is not None
        else "via Actions"
    )
    repos_val = (
        str(stats["public_repos"])
        if stats.get("public_repos") is not None
        else "LIVE API"
    )
    stars_sub = (
        f"{stats['total_stars']} stars owned"
        if stats.get("total_stars") is not None
        else "REST / GraphQL"
    )

    if live and stats.get("contributions_year") is not None:
        status_pill = f"LIVE DATA · {stats['updated_utc']}"
        skyline_sub = f"Last 12 weeks (84 real days) · Peak day: {stats['max_day_count']} commits"
        skyline_badge = "SYNCED · DAILY"
    else:
        status_pill = "PROFILE READY · AUTO-SYNC ON GITHUB"
        skyline_sub = "Illustrative 12×7 shape · Real daily commits populate on GitHub Actions"
        skyline_badge = "AUTO · DAILY CRON"

    # Concentric Language Rings (exact % arc when live, honest labeled preview otherwise)
    short_names = {"Jupyter Notebook": "Jupyter", "TypeScript": "TypeScript"}
    langs = stats["languages"][:4]
    radii = [72, 57, 42, 27]
    widths = [8.5, 8.5, 8.5, 7.5]
    durations = [30, 38, 44, 50]
    fallback_fracs = [0.68, 0.50, 0.38, 0.30]
    ring_svg: list[str] = []
    legend_svg: list[str] = []
    has_real_pct = any(pct is not None for _, pct, _ in langs)

    for i, (name, pct, color) in enumerate(langs):
        rad = radii[i]
        sw = widths[i]
        circ = 2.0 * math.pi * rad
        frac = max(0.06, min(0.96, (pct / 100.0) if pct is not None else fallback_fracs[i]))
        dash = circ * frac
        gap = max(0.0, circ - dash)
        dur = durations[i]
        a_from, a_to = ("0", "360") if i % 2 == 0 else ("360", "0")
        glow_attr = ' filter="url(#glow)"' if i == 0 else ""

        ring_svg.append(f'<circle r="{rad}" fill="none" stroke="#162E44" stroke-width="{sw}"/>')
        if has_real_pct:
            # Anchor real % arc cleanly from top (-90 deg) with subtle gentle opacity breathing
            ring_svg.append(
                f'<circle r="{rad}" fill="none" stroke="{color}" stroke-width="{sw}" '
                f'stroke-linecap="round" stroke-dasharray="{dash:.1f} {gap:.1f}" '
                f'transform="rotate(-90)"{glow_attr}>'
                f'<animate attributeName="opacity" values="0.88;1;0.88" dur="{3.2 + i * 0.5:.1f}s" repeatCount="indefinite"/>'
                f"</circle>"
            )
        else:
            ring_svg.append(
                f'<g><animateTransform attributeName="transform" type="rotate" '
                f'from="{a_from}" to="{a_to}" dur="{dur}s" repeatCount="indefinite"/>'
                f'<circle r="{rad}" fill="none" stroke="{color}" stroke-width="{sw}" '
                f'stroke-linecap="round" stroke-dasharray="{dash:.1f} {gap:.1f}"{glow_attr}/></g>'
            )

        ly = 196 + i * 28
        display_name = short_names.get(name, name)
        label_text = f"{escape(display_name)} {pct:.1f}%" if pct is not None else escape(display_name)
        legend_svg.append(
            f'<circle cx="1104" cy="{ly}" r="4.2" fill="{color}"/>'
            f'<text x="1115" y="{ly + 3.5}">{label_text}</text>'
        )

    lang_sub = "Real byte % · Owned public repos" if has_real_pct else "Stack from README · % synced via API"
    lang_note = "excluding forks" if has_real_pct else "no invented %"
    center_ring_label = "LIVE" if has_real_pct else "API"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720" role="img" aria-labelledby="t d">
<title id="t">Aadhil Ahamath — 3D GitHub Analytics Command Center</title>
<desc id="d">Animated glassmorphic 3D HUD featuring Aadhil Ahamath's profile portrait, 12-week isometric contribution skyline, language rings, 5 featured builds, and AI systems wireframe globe.</desc>
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#040814"/>
    <stop offset="50%" stop-color="#081224"/>
    <stop offset="100%" stop-color="#0E1028"/>
  </linearGradient>
  <linearGradient id="panel" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#0F1E34" stop-opacity="0.88"/>
    <stop offset="100%" stop-color="#081120" stop-opacity="0.90"/>
  </linearGradient>
  <linearGradient id="borderGlow" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#7CFFCB" stop-opacity="0.55"/>
    <stop offset="50%" stop-color="#23C8F5" stop-opacity="0.32"/>
    <stop offset="100%" stop-color="#A78BFA" stop-opacity="0.45"/>
  </linearGradient>
  <linearGradient id="emeraldCyan" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="#7CFFCB"/>
    <stop offset="100%" stop-color="#23C8F5"/>
  </linearGradient>
  <radialGradient id="avatarHalo" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="#7CFFCB" stop-opacity="0.38"/>
    <stop offset="58%" stop-color="#23C8F5" stop-opacity="0.18"/>
    <stop offset="100%" stop-color="#A78BFA" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="avatarTint" cx="50%" cy="50%" r="50%">
    <stop offset="68%" stop-color="#071526" stop-opacity="0"/>
    <stop offset="100%" stop-color="#071526" stop-opacity="0.48"/>
  </radialGradient>
  <radialGradient id="ambCyan" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="#23C8F5" stop-opacity="0.20"/>
    <stop offset="100%" stop-color="#23C8F5" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="ambViolet" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="#A78BFA" stop-opacity="0.22"/>
    <stop offset="100%" stop-color="#A78BFA" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="ambEmerald" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="#7CFFCB" stop-opacity="0.17"/>
    <stop offset="100%" stop-color="#7CFFCB" stop-opacity="0"/>
  </radialGradient>
  <pattern id="bgGrid" width="36" height="36" patternUnits="userSpaceOnUse">
    <path d="M36 0H0V36" fill="none" stroke="#23C8F5" stroke-opacity="0.06" stroke-width="1"/>
  </pattern>
  <filter id="glow" x="-30%" y="-30%" width="160%" height="160%">
    <feGaussianBlur stdDeviation="4" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <clipPath id="avatarClip">
    <circle cx="0" cy="0" r="64"/>
  </clipPath>
  <path id="stream1" d="M 730 278 C 805 220, 860 205, 922 195"/>
  <path id="stream2" d="M 710 355 C 795 390, 855 430, 924 472"/>
  <path id="stream3" d="M 590 412 C 580 436, 560 452, 520 472"/>
</defs>

<!-- Background canvas -->
<rect width="1280" height="720" rx="22" fill="url(#bg)"/>
<rect width="1280" height="720" rx="22" fill="url(#bgGrid)"/>
<ellipse cx="620" cy="300" rx="340" ry="200" fill="url(#ambEmerald)"/>
<ellipse cx="173" cy="196" rx="185" ry="155" fill="url(#ambViolet)"/>
<ellipse cx="1090" cy="510" rx="210" ry="170" fill="url(#ambCyan)"/>

<!-- Top HUD Chrome Bar -->
<rect x="28" y="20" width="1224" height="44" rx="12" fill="url(#panel)" stroke="url(#borderGlow)" stroke-width="1.2"/>
<circle cx="52" cy="42" r="5" fill="#7CFFCB" opacity="0.88"/>
<circle cx="70" cy="42" r="5" fill="#23C8F5" opacity="0.72"/>
<circle cx="88" cy="42" r="5" fill="#A78BFA" opacity="0.72"/>
<text x="114" y="47" fill="#E8F9F5" font-family="ui-monospace,Consolas,monospace" font-size="13" letter-spacing="1.2">github.com / {escape(username)}</text>
<rect x="900" y="30" width="338" height="24" rx="12" fill="#0A1A2D" stroke="#7CFFCB" stroke-opacity="0.35"/>
<circle cx="916" cy="42" r="3.5" fill="#7CFFCB">
  <animate attributeName="opacity" values="1;0.25;1" dur="2.2s" repeatCount="indefinite"/>
</circle>
<text x="928" y="46" fill="#7CFFCB" font-family="ui-monospace,Consolas,monospace" font-size="10.4" letter-spacing="0.9">{escape(status_pill)}</text>

<!-- ==================== LEFT COLUMN: PROFILE HUD WITH REAL PHOTO ==================== -->
<rect x="28" y="80" width="290" height="608" rx="16" fill="url(#panel)" stroke="url(#borderGlow)" stroke-width="1.2"/>

<!-- Holographic Portrait Frame (Back orbit -> Photo -> Rim -> Front orbit) -->
<g transform="translate(173 188)">
  <circle r="92" fill="url(#avatarHalo)"/>
  <!-- Back orbital halves -->
  <path d="M -98 0 A 98 30 0 0 1 98 0" fill="none" stroke="#A78BFA" stroke-width="2" opacity="0.55" transform="rotate(-17)"/>
  <path d="M -88 0 A 88 26 0 0 1 88 0" fill="none" stroke="#23C8F5" stroke-width="1.5" opacity="0.42" transform="rotate(21)"/>

  <!-- Rotating faint segmented halo -->
  <g>
    <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="36s" repeatCount="indefinite"/>
    <circle r="73" fill="none" stroke="#7CFFCB" stroke-width="1.4" stroke-dasharray="14 10 4 10" opacity="0.55"/>
  </g>

  <!-- Clipped Real Profile Portrait -->
  <circle r="67" fill="#071526" stroke="url(#emeraldCyan)" stroke-width="2.4" filter="url(#glow)"/>
  <image href="{avatar_uri}" x="-64" y="-64" width="128" height="128" preserveAspectRatio="xMidYMid slice" clip-path="url(#avatarClip)"/>
  <circle r="64" fill="url(#avatarTint)"/>
  <circle r="64" fill="none" stroke="#7CFFCB" stroke-opacity="0.72" stroke-width="1.4"/>

  <!-- Front orbital halves (true depth occlusion across portrait border) -->
  <path d="M -98 0 A 98 30 0 0 0 98 0" fill="none" stroke="#7CFFCB" stroke-width="2.2" filter="url(#glow)" transform="rotate(-17)"/>
  <path d="M -88 0 A 88 26 0 0 0 88 0" fill="none" stroke="#23C8F5" stroke-width="1.7" opacity="0.88" transform="rotate(21)"/>

  <!-- Orbiting neon node -->
  <g transform="rotate(-17)">
    <circle r="3.6" fill="#FFFFFF" filter="url(#glow)">
      <animateMotion dur="6.2s" repeatCount="indefinite" path="M -98 0 A 98 30 0 1 0 98 0 A 98 30 0 1 0 -98 0"/>
    </circle>
  </g>

  <!-- Small active status badge -->
  <circle cx="48" cy="48" r="9" fill="#081224" stroke="#7CFFCB" stroke-width="1.5"/>
  <circle cx="48" cy="48" r="4.5" fill="#7CFFCB">
    <animate attributeName="opacity" values="1;0.35;1" dur="2.1s" repeatCount="indefinite"/>
  </circle>
</g>

<!-- Profile identity -->
<text x="173" y="302" text-anchor="middle" fill="#F2FFFC" font-family="system-ui,Segoe UI,Arial,sans-serif" font-size="22" font-weight="800" letter-spacing="1.2">AADHIL AHAMATH</text>
<text x="173" y="324" text-anchor="middle" fill="#7CFFCB" font-family="ui-monospace,Consolas,monospace" font-size="11.5" letter-spacing="0.5">@{escape(username)}</text>
<text x="173" y="352" text-anchor="middle" fill="#B6CFE0" font-family="system-ui,Segoe UI,Arial,sans-serif" font-size="12">B.E. CSE · AI &amp; Machine Learning</text>
<text x="173" y="370" text-anchor="middle" fill="#7FA1B8" font-family="ui-monospace,Consolas,monospace" font-size="10.8">PSG College of Tech · 2025–2029</text>

<line x1="52" y1="392" x2="294" y2="392" stroke="url(#emeraldCyan)" stroke-opacity="0.35" stroke-width="1"/>

<!-- Live KPI Cards -->
<rect x="48" y="410" width="120" height="68" rx="11" fill="#0B1B30" stroke="#23C8F5" stroke-opacity="0.38"/>
<text x="61" y="432" fill="#7FA1B8" font-family="ui-monospace,Consolas,monospace" font-size="9.3" letter-spacing="0.7">COMMITS / YR</text>
<text x="61" y="457" fill="#7CFFCB" font-family="ui-monospace,Consolas,monospace" font-size="17" font-weight="700">{escape(commits_val)}</text>
<text x="61" y="470" fill="#6D8FA8" font-family="system-ui,Arial,sans-serif" font-size="9.2">{escape(commits_sub)}</text>

<rect x="178" y="410" width="120" height="68" rx="11" fill="#0B1B30" stroke="#A78BFA" stroke-opacity="0.40"/>
<text x="191" y="432" fill="#7FA1B8" font-family="ui-monospace,Consolas,monospace" font-size="9.3" letter-spacing="0.7">PUBLIC REPOS</text>
<text x="191" y="457" fill="#C4B5FD" font-family="ui-monospace,Consolas,monospace" font-size="17" font-weight="700">{escape(repos_val)}</text>
<text x="191" y="470" fill="#6D8FA8" font-family="system-ui,Arial,sans-serif" font-size="9.2">{escape(stars_sub)}</text>

<!-- Engineering Focus Areas -->
<text x="48" y="510" fill="#7CFFCB" font-family="ui-monospace,Consolas,monospace" font-size="10.5" letter-spacing="1.6">FOCUS DOMAINS</text>
<g font-family="system-ui,Segoe UI,Arial,sans-serif" font-size="12" fill="#DCECF6">
  <rect x="48" y="522" width="250" height="29" rx="7" fill="#0D1F36" stroke="#7CFFCB" stroke-opacity="0.18"/>
  <circle cx="64" cy="536.5" r="3.2" fill="#7CFFCB"/><text x="76" y="540.5">Language Models &amp; Transformers</text>

  <rect x="48" y="559" width="250" height="29" rx="7" fill="#0D1F36" stroke="#23C8F5" stroke-opacity="0.18"/>
  <circle cx="64" cy="573.5" r="3.2" fill="#23C8F5"/><text x="76" y="577.5">Applied ML &amp; Evaluation</text>

  <rect x="48" y="596" width="250" height="29" rx="7" fill="#0D1F36" stroke="#A78BFA" stroke-opacity="0.18"/>
  <circle cx="64" cy="610.5" r="3.2" fill="#A78BFA"/><text x="76" y="614.5">Local-First AI Systems (Ollama)</text>

  <rect x="48" y="633" width="250" height="29" rx="7" fill="#0D1F36" stroke="#5EEAD4" stroke-opacity="0.18"/>
  <circle cx="64" cy="647.5" r="3.2" fill="#5EEAD4"/><text x="76" y="651.5">Full-Stack &amp; API Engineering</text>
</g>

<!-- ==================== CENTER HERO: 3D CONTRIBUTION SKYLINE ==================== -->
<rect x="338" y="80" width="560" height="372" rx="16" fill="url(#panel)" stroke="url(#borderGlow)" stroke-width="1.2"/>
<text x="362" y="110" fill="#7CFFCB" font-family="ui-monospace,Consolas,monospace" font-size="11.5" letter-spacing="1.8">3D CONTRIBUTION SKYLINE</text>
<text x="362" y="130" fill="#9BB6C9" font-family="system-ui,Segoe UI,Arial,sans-serif" font-size="11.2">{escape(skyline_sub)}</text>

<rect x="748" y="96" width="130" height="24" rx="12" fill="#0A2233" stroke="#7CFFCB" stroke-opacity="0.38"/>
<text x="813" y="112" text-anchor="middle" fill="#7CFFCB" font-family="ui-monospace,Consolas,monospace" font-size="9.8">{escape(skyline_badge)}</text>

<!-- Base isometric floor grid -->
<g stroke="#23C8F5" stroke-opacity="0.18" stroke-width="0.9">
  {''.join(floor_lines)}
</g>

<!-- Painter's-order 3D Isometric Bars -->
<g>
  {''.join(bars)}
</g>

<!-- ==================== BOTTOM CENTER: FEATURED BUILDS BRANCH GRAPH ==================== -->
<rect x="338" y="472" width="560" height="216" rx="16" fill="url(#panel)" stroke="url(#borderGlow)" stroke-width="1.2"/>
<text x="362" y="501" fill="#23C8F5" font-family="ui-monospace,Consolas,monospace" font-size="11.5" letter-spacing="1.8">FEATURED BUILDS · BRANCH TOPOLOGY</text>

<g>
  <line x1="366" y1="590" x2="418" y2="590" stroke="#7CFFCB" stroke-width="2.5"/>
  <circle cx="372" cy="590" r="10" fill="#0B2A32" stroke="#7CFFCB" stroke-width="2"/>
  <text x="372" y="594" text-anchor="middle" fill="#7CFFCB" font-family="ui-monospace,monospace" font-size="10">&lt;/&gt;</text>
  <circle cx="418" cy="590" r="5" fill="#7CFFCB" filter="url(#glow)"/>
</g>

<g fill="none" stroke-width="2.2" stroke-linecap="round">
  <path id="b1" d="M 418 590 C 455 590, 455 524, 504 524" stroke="#7CFFCB"/>
  <path id="b2" d="M 418 590 C 458 590, 462 557, 504 557" stroke="#23C8F5"/>
  <path id="b3" d="M 418 590 L 504 590" stroke="#A78BFA"/>
  <path id="b4" d="M 418 590 C 458 590, 462 623, 504 623" stroke="#FBBF24"/>
  <path id="b5" d="M 418 590 C 455 590, 455 656, 504 656" stroke="#5EEAD4"/>
</g>

<g>
  <circle r="3" fill="#FFFFFF" filter="url(#glow)"><animateMotion dur="3.4s" repeatCount="indefinite"><mpath href="#b1"/></animateMotion></circle>
  <circle r="3" fill="#FFFFFF" filter="url(#glow)"><animateMotion dur="3.8s" begin="0.5s" repeatCount="indefinite"><mpath href="#b2"/></animateMotion></circle>
  <circle r="3" fill="#FFFFFF" filter="url(#glow)"><animateMotion dur="2.9s" begin="1.1s" repeatCount="indefinite"><mpath href="#b3"/></animateMotion></circle>
  <circle r="3" fill="#FFFFFF" filter="url(#glow)"><animateMotion dur="4.1s" begin="0.8s" repeatCount="indefinite"><mpath href="#b4"/></animateMotion></circle>
  <circle r="3" fill="#FFFFFF" filter="url(#glow)"><animateMotion dur="3.5s" begin="1.5s" repeatCount="indefinite"><mpath href="#b5"/></animateMotion></circle>
</g>

<g font-family="ui-monospace,Consolas,monospace">
  <rect x="504" y="510" width="372" height="27" rx="8" fill="#0B2230" stroke="#7CFFCB" stroke-opacity="0.48"/>
  <circle cx="519" cy="523.5" r="4" fill="#7CFFCB"/>
  <text x="531" y="527.5" fill="#F0FFFC" font-size="11.5" font-weight="700">01 / PythonMind</text>
  <text x="864" y="527.5" text-anchor="end" fill="#9AEFD6" font-size="10">PyTorch SLM · Qwen2.5-Coder</text>

  <rect x="504" y="543" width="372" height="27" rx="8" fill="#0B2034" stroke="#23C8F5" stroke-opacity="0.48"/>
  <circle cx="519" cy="556.5" r="4" fill="#23C8F5"/>
  <text x="531" y="560.5" fill="#F0FBFF" font-size="11.5" font-weight="700">02 / Legioners</text>
  <text x="864" y="560.5" text-anchor="end" fill="#9EE2FA" font-size="10">FastAPI · YOLO · React · SQLite</text>

  <rect x="504" y="576" width="372" height="27" rx="8" fill="#171738" stroke="#A78BFA" stroke-opacity="0.52"/>
  <circle cx="519" cy="589.5" r="4" fill="#A78BFA"/>
  <text x="531" y="593.5" fill="#F5F3FF" font-size="11.5" font-weight="700">03 / JARVIS</text>
  <text x="864" y="593.5" text-anchor="end" fill="#CBBDFD" font-size="10">Private · Local Ollama · Voice</text>

  <rect x="504" y="609" width="372" height="27" rx="8" fill="#231D15" stroke="#FBBF24" stroke-opacity="0.48"/>
  <circle cx="519" cy="622.5" r="4" fill="#FBBF24"/>
  <text x="531" y="626.5" fill="#FFFBEB" font-size="11.5" font-weight="700">04 / Al–Cu Welding ML</text>
  <text x="864" y="626.5" text-anchor="end" fill="#FCD980" font-size="10">Provenance · Grouped Eval</text>

  <rect x="504" y="642" width="372" height="27" rx="8" fill="#0B242B" stroke="#5EEAD4" stroke-opacity="0.48"/>
  <circle cx="519" cy="655.5" r="4" fill="#5EEAD4"/>
  <text x="531" y="659.5" fill="#F0FDFA" font-size="11.5" font-weight="700">05 / PySLM</text>
  <text x="864" y="659.5" text-anchor="end" fill="#99F6E4" font-size="10">Compact Decoder · CPU Paths</text>
</g>

<!-- ==================== TOP RIGHT: LANGUAGE RINGS ==================== -->
<rect x="918" y="80" width="334" height="274" rx="16" fill="url(#panel)" stroke="url(#borderGlow)" stroke-width="1.2"/>
<text x="940" y="109" fill="#7CFFCB" font-family="ui-monospace,Consolas,monospace" font-size="11.5" letter-spacing="1.6">LANGUAGE RINGS</text>
<text x="940" y="128" fill="#8DAAC0" font-family="system-ui,Segoe UI,Arial,sans-serif" font-size="10.8">{escape(lang_sub)}</text>

<g transform="translate(1012 236)">
  {''.join(ring_svg)}
  <text y="4" text-anchor="middle" fill="#DDF9F3" font-family="ui-monospace,monospace" font-size="9.5" font-weight="700">{escape(center_ring_label)}</text>
</g>

<g font-family="ui-monospace,Consolas,monospace" font-size="10.2" fill="#E6F5F9">
  {''.join(legend_svg)}
  <text x="1100" y="316" fill="#6F90A8" font-size="9.3">{escape(lang_note)}</text>
</g>

<!-- ==================== BOTTOM RIGHT: AI SYSTEMS WIREFRAME GLOBE ==================== -->
<rect x="918" y="374" width="334" height="314" rx="16" fill="url(#panel)" stroke="url(#borderGlow)" stroke-width="1.2"/>
<text x="940" y="403" fill="#A78BFA" font-family="ui-monospace,Consolas,monospace" font-size="11.5" letter-spacing="1.6">AI SYSTEMS &amp; STACK MAP</text>
<text x="940" y="421" fill="#8DAAC0" font-family="system-ui,Segoe UI,Arial,sans-serif" font-size="10.8">Orbital wireframe globe · Animated nodes</text>

<g>
  <circle cx="{gx}" cy="{gy}" r="{gr}" fill="#07182B" fill-opacity="0.7" stroke="#7CFFCB" stroke-opacity="0.4" stroke-width="1.3"/>
  {''.join(globe_paths)}
  <path d="M 1012 496 Q 1082 418 1160 478" fill="none" stroke="#7CFFCB" stroke-width="1.8" opacity="0.9" filter="url(#glow)"/>
  <path d="M 1020 558 Q 1095 495 1152 544" fill="none" stroke="#A78BFA" stroke-width="1.5" opacity="0.85"/>
  <circle cx="1012" cy="496" r="3.5" fill="#7CFFCB"><animate attributeName="r" values="2.5;5;2.5" dur="2.5s" repeatCount="indefinite"/></circle>
  <circle cx="1160" cy="478" r="3.5" fill="#23C8F5"><animate attributeName="r" values="2.5;5;2.5" dur="3s" repeatCount="indefinite"/></circle>
  <circle cx="1090" cy="466" r="3.2" fill="#FFFFFF"/>
  <circle cx="1020" cy="558" r="3" fill="#A78BFA"/>
  <circle cx="1152" cy="544" r="3.2" fill="#5EEAD4"/>
  <ellipse cx="{gx}" cy="{gy}" rx="116" ry="26" fill="none" stroke="#23C8F5" stroke-width="1.4" stroke-dasharray="6 9" opacity="0.7" transform="rotate(-14 {gx} {gy})">
    <animate attributeName="stroke-dashoffset" from="0" to="120" dur="8s" repeatCount="indefinite"/>
  </ellipse>
</g>

<g font-family="ui-monospace,Consolas,monospace" font-size="10.2" text-anchor="middle">
  <rect x="942" y="624" width="68" height="24" rx="6" fill="#0B2230" stroke="#7CFFCB" stroke-opacity="0.38"/>
  <text x="976" y="640" fill="#7CFFCB">PyTorch</text>
  <rect x="1018" y="624" width="68" height="24" rx="6" fill="#0B2034" stroke="#23C8F5" stroke-opacity="0.38"/>
  <text x="1052" y="640" fill="#23C8F5">FastAPI</text>
  <rect x="1094" y="624" width="60" height="24" rx="6" fill="#171738" stroke="#A78BFA" stroke-opacity="0.38"/>
  <text x="1124" y="640" fill="#CBBDFD">React</text>
  <rect x="1162" y="624" width="68" height="24" rx="6" fill="#0B242B" stroke="#5EEAD4" stroke-opacity="0.38"/>
  <text x="1196" y="640" fill="#5EEAD4">Ollama</text>
</g>
<text x="1085" y="670" text-anchor="middle" fill="#6F90A8" font-family="ui-monospace,Consolas,monospace" font-size="9.2">Hugging Face · scikit-learn · Git · VS Code</text>

<!-- ==================== CONNECTING DATA STREAM ARCS ==================== -->
<g fill="none" stroke-width="1.6" stroke-dasharray="5 7" opacity="0.68">
  <use href="#stream1" stroke="#7CFFCB"><animate attributeName="stroke-dashoffset" from="0" to="-48" dur="2.6s" repeatCount="indefinite"/></use>
  <use href="#stream2" stroke="#23C8F5"><animate attributeName="stroke-dashoffset" from="0" to="-48" dur="3.1s" repeatCount="indefinite"/></use>
  <use href="#stream3" stroke="#A78BFA"><animate attributeName="stroke-dashoffset" from="0" to="-48" dur="2.9s" repeatCount="indefinite"/></use>
</g>
<circle r="3.4" fill="#FFFFFF" filter="url(#glow)"><animateMotion dur="2.8s" repeatCount="indefinite"><mpath href="#stream1"/></animateMotion></circle>
<circle r="3.4" fill="#7CFFCB" filter="url(#glow)"><animateMotion dur="3.3s" begin="0.8s" repeatCount="indefinite"><mpath href="#stream2"/></animateMotion></circle>
<circle r="3.2" fill="#23C8F5" filter="url(#glow)"><animateMotion dur="2.6s" begin="0.4s" repeatCount="indefinite"><mpath href="#stream3"/></animateMotion></circle>

<rect x="1" y="1" width="1278" height="718" rx="21" fill="none" stroke="#5DEBD5" stroke-opacity="0.22"/>
</svg>
'''


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate animated 3D GitHub Command Center SVG.")
    parser.add_argument("--username", default=os.environ.get("GITHUB_USERNAME", DEFAULT_USER))
    parser.add_argument("--avatar", type=Path, default=AVATAR_PATH)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--preview", action="store_true", help="Skip network calls and render honest preview labels.")
    args = parser.parse_args()

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    avatar_uri = load_avatar_data_uri(args.avatar)

    if args.preview:
        stats = {
            "live": False,
            "contributions_year": None,
            "public_repos": None,
            "total_stars": None,
            "active_days_84": None,
            "max_day_count": None,
            "grid": PREVIEW_GRID,
            "languages": [
                ("Python", None, "#7CFFCB"),
                ("JavaScript", None, "#FBBF24"),
                ("C", None, "#23C8F5"),
                ("Java", None, "#A78BFA"),
            ],
            "updated_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        }
    else:
        stats = fetch_github_data(args.username, token)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    svg = render_svg(args.username, stats, avatar_uri)
    args.output.write_text(svg, encoding="utf-8")
    print(f"Wrote {args.output} ({args.output.stat().st_size:,} bytes, live={stats['live']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
