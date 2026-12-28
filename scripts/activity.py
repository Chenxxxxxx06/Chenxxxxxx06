"""Build the two activity cards from one snapshot of the public profile."""

import calendar
from datetime import timedelta
from pathlib import Path
from xml.etree import ElementTree

from github_data import fetch
from profile import AMBER, FONT, OUTPUT, TEXT

LEVELS = ("#202d3c", "#224f5a", "#268276", "#49b494", "#91e7b7")

# The orange tabby from the old profile, now chasing a star.
CAT = [
    "           x    x ",
    " xx       xox  xox",
    "xcx       xooxxoox",
    "xox       xoofofox",
    " xfxxxxxxxoocooocx",
    "  xoofoofxocxocxox",
    "  xofoofooxccfccx ",
    " xoooooooooxcccx  ",
    " xooccooocccx     ",
    " xooxxxxxoox      ",
]
PALETTE = {"x": "#0a121b", "o": "#ffae5b", "c": "#fff0c3", "f": "#d56736"}


def sprite(rows):
    paths = []
    for letter, color in PALETTE.items():
        d = "".join(f"M{x} {y}h1v1h-1z" for y, row in enumerate(rows)
                    for x, char in enumerate(row) if char == letter)
        if d:
            paths.append(f'<path fill="{color}" d="{d}"/>')
    return "".join(paths)


def tabby(width, top, scale):
    distance = int((width - 72) / (2 * scale)) - 28
    legs = sprite(["  xcx    xcx", "  xxx    xxx"])
    running = sprite([" xcx      xcx", " xxx      xxx"])
    return f"""<style>
@media (prefers-reduced-motion: no-preference) {{
  #run {{animation: run 24s linear infinite}}
  #face {{animation: turn 24s steps(1) infinite}}
  #cat {{animation: jump 3s infinite}}
  #legs {{animation: step .38s steps(1) infinite}}
  #stride {{animation: step .38s -.19s steps(1) infinite}}
  #star {{animation: glint 1.5s ease-in-out infinite}}
}}
@keyframes run {{
  0%,100% {{transform:translateX(0)}}
  25% {{transform:translateX({distance}px)}}
  75% {{transform:translateX(-{distance}px)}}
}}
@keyframes turn {{0%,75% {{transform:scaleX(1)}} 25% {{transform:scaleX(-1)}}}}
@keyframes jump {{0%,48%,80%,100% {{transform:translateY(0)}} 64% {{transform:translateY(-8px)}}}}
@keyframes step {{0% {{opacity:1}} 50% {{opacity:0}}}}
@keyframes glint {{0%,100% {{opacity:1}} 50% {{opacity:.5;transform:translateY(-3px)}}}}
</style>
<g transform="translate({width/2} {top}) scale({scale})" shape-rendering="crispEdges">
  <g id="run"><g id="face">
    <g id="cat"><g transform="translate(-9 -6)">
      {sprite(CAT)}
      <g transform="translate(0 10)"><g id="legs">{legs}</g><g id="stride" opacity="0">{running}</g></g>
    </g></g>
    <g id="star">
      <path fill="#101520" d="M19 -7h3v2h2v2h2v3h-2v2h-2v2h-3V2h-2V0h-2v-3h2v-2h2z"/>
      <path fill="#ffbd61" d="M20 -6h1v2h2v2h2v1h-2v2h-2v2h-1V1h-2v-2h-2v-1h2v-2h2z"/>
      <path fill="#fff5b2" d="M20 -4h1v2h2v1h-2v2h-1v-2h-2v-1h2z"/>
    </g>
  </g></g>
</g>"""


def activity(data, mobile=False):
    days = data["days"]
    start, end = days[0][0], days[-1][0]
    sunday = start - timedelta(days=(start.weekday() + 1) % 7)
    columns = (end - sunday).days // 7 + 1
    width, height = (430, 158) if mobile else (920, 207)
    pad, left, top = (16, 16, 58) if mobile else (22, 56, 65)
    step = (width - left - pad) / columns
    tile = step - (1.4 if mobile else 2.6)
    count = f'{data["contributions"]:,}'
    summary = f"{count} contributions in the last year"
    out = [f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" font-family="{FONT}" font-size="14" fill="{TEXT}">
<title>{summary} · {start} — {end}</title>
<rect x=".5" y=".5" width="{width-1}" height="{height-1}" rx="12" fill="#0e141d" stroke="#2a3544"/>
<text x="{pad}" y="29" font-size="16"><tspan fill="{AMBER}" font-weight="bold">{count}</tspan> contributions in the last year</text>"""]
    stats = '  ·  '.join(f'<tspan fill="{TEXT}" font-weight="bold">{data[key]:,}</tspan> {key}'
                         for key in ("repos", "stars", "followers"))
    x, y, anchor = (pad, 138, "start") if mobile else (width-pad, 29, "end")
    out.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="#9ab1ca">{stats}</text>')

    def label(x, y, text):
        out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="12" fill="#a0b0c4">{text}</text>')

    if not mobile:
        for row, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
            label(pad, top + row*step + 11, name)
        label(pad, 193, f"{start} — {end}")
        label(736, 193, "Less")
        for i, color in enumerate(LEVELS):
            out.append(f'<rect x="{774+17*i}" y="182" width="13" height="13" rx="2" fill="{color}"/>')
        label(866, 193, "More")

    for day, level in days:
        col, row = divmod((day - sunday).days, 7)
        x, y = left + step*col, top + step*row
        if day.day == 1 and col < columns-3:
            label(x, top-8, calendar.month_abbr[day.month])
        out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{tile:.1f}" height="{tile:.1f}" '
                   f'rx="{1 if mobile else 2.4}" fill="{LEVELS[level]}"/>')
    out.append(tabby(width, round(top + 4.5*step), 1.3 if mobile else 2.2))
    return "\n".join(out) + "\n</svg>\n"


if __name__ == "__main__":
    data = fetch()
    for mobile in (False, True):
        svg = activity(data, mobile)
        ElementTree.fromstring(svg)
        name = "activity-mobile.svg" if mobile else "activity.svg"
        (OUTPUT / name).write_text(svg, encoding="utf-8", newline="\n")
