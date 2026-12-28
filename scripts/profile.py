"""Run python scripts/profile.py after editing the profile or ASCII art."""

from html import escape
from itertools import groupby
from pathlib import Path

OUTPUT = Path(__file__).resolve().parents[1] / "assets" / "terminal"
FONT = "Consolas, 'Liberation Mono', Menlo, 'Courier New', monospace"
AMBER, MINT, TEXT = "#ffaf76", "#7ee3bc", "#e0e9f3"
SECTIONS = [
    ("", [
        ("Name", "Chen Xi · 陈曦"),
        ("School", "Northwestern Polytechnical University"),
        ("Role", "Software Engineering undergrad"),
        ("Next", "PhD @ Peking University (2027, planned)"),
        ("Status", "Open to internships"),
    ]),
    ("Research", [
        ("Focus", "Multimodal AI · Embodied AI · Agents"),
        ("Argus", "Agents for long-running research"),
        ("LabVLA", "Teaching robots lab protocols"),
    ]),
    ("Toolkit", [
        ("Lang", "Python · TypeScript · JavaScript · SQL"),
        ("Web", "React · Next.js · FastAPI · Node.js"),
        ("Tools", "Linux · Docker · Codex · Claude Code"),
    ]),
    ("Contact", [
        ("Web", "chenxxxxxx06.github.io"),
        ("Email", "chenxxxxxx@mail.nwpu.edu.cn"),
    ]),
]


def portrait(x, y, width):
    """Shade the portrait using just the characters in the text file."""
    lines = Path(__file__).with_name("portrait.txt").read_text().splitlines()
    ramp = " .:;-=+!*oxnasw0%#@"
    colors = ["#2c4154", "#4f6980", "#6994ad", "#91b2cc", "#b9d1e1", "#e0f2fa", "#fff4d7"]
    cell = width / max(map(len, lines))
    out = ["<style>" + "".join(f".c{i}{{fill:{c}}}" for i, c in enumerate(colors)) + "</style>",
           f'<g font-size="{cell/0.55:.2f}" font-weight="bold" aria-hidden="true">']
    for index, row in enumerate(lines):
        chars = row.lstrip()
        if not chars:
            continue
        left = x + (len(row) - len(chars)) * cell
        top = y + (index + 1) * width / len(lines)
        out.append(f'<text x="{left:.2f}" y="{top:.2f}" textLength="{cell*len(chars):.2f}" '
                   'lengthAdjust="spacingAndGlyphs">')
        for tone, run in groupby(chars, key=lambda char: ramp.index(char) // 3):
            glyphs = "".join(run).replace(" ", "&#160;")
            out.append(f'<tspan class="c{tone}">{glyphs}</tspan>')
        out.append("</text>\n")
    return "".join(out) + "</g>"


def profile(mobile=False):
    w, h = (430, 728) if mobile else (920, 478)
    x, right = (18, 412) if mobile else (403, 894)
    size = 13.4 if mobile else 16
    cell = size * 0.56
    out = [f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="{FONT}" font-size="{size}">
<title>Chen Xi · 陈曦 — Software Engineering at NPU</title>
<defs>
  <radialGradient id="bg" cx="{'.5' if mobile else '.19'}" cy="{'.2' if mobile else '.43'}" r=".65">
    <stop stop-color="#162537"/><stop offset="1" stop-color="#0e141d"/>
  </radialGradient>
</defs>
<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="13" fill="url(#bg)" stroke="#2a3544"/>
<text x="{x}" y="33" font-weight="bold" font-size="{size+1.5}" fill="{TEXT}"><tspan fill="{AMBER}">chen@nwpu</tspan><tspan fill="#8dc7ff">:~</tspan><tspan fill="{MINT}">$</tspan> fastfetch</text>
<path d="M{x+int((size+1.5)*13.4)} 28 H{right}" stroke="#405269"/>""",
           portrait(87, 41, 256) if mobile else portrait(9, 42, 379)]
    y = 319 if mobile else 64
    for title, rows in SECTIONS:
        if title:
            y += 12
            start = x + 26 + int(cell * len(title))
            out.append(f'<path d="M{x} {y-5} h7 M{start} {y-5} H{right}" stroke="#435467"/>')
            out.append(f'<text x="{x+14}" y="{y}" fill="#a6d5ff" font-weight="bold">{title}</text>')
            y += 22
        for label, value in rows:
            units = sum(2 if ord(ch) > 255 else 1 for ch in value)
            dot_start = x + (len(label)+1)*cell + 9
            dot_end = right - units*cell - 9
            if dot_end > dot_start:
                out.append(f'<path d="M{dot_start:.1f} {y-2} H{dot_end:.1f}" stroke="#51647b" '
                           'stroke-linecap="round" stroke-width="1.5" stroke-dasharray=".1 6.3"/>')
            color = MINT if label == "Status" else TEXT
            out.append(f'<text x="{x}" y="{y}" fill="{AMBER}">{label}:</text>'
                       f'<text x="{right}" y="{y}" text-anchor="end" textLength="{units*cell:.1f}" lengthAdjust="spacingAndGlyphs" fill="{color}">{escape(value)}</text>')
            y += 21
    y += 13
    out.append(f"""<path d="M{x+1} {y-11} l6 5 -6 5" fill="none" stroke="{MINT}" stroke-width="2.3"/>
<text x="{x+18}" y="{y}" font-size="{size-0.5}" fill="#bacde0" font-family="'Microsoft YaHei', 'PingFang SC', sans-serif">玩的明白么？</text>
<style>@media (prefers-reduced-motion: no-preference) {{ #cursor {{ animation: blink 1.4s steps(1) infinite }} @keyframes blink {{ 60% {{ opacity: 0 }} }} }}</style>
<rect id="cursor" x="{x+18+int(6*size)}" y="{y-13}" width="8" height="15" fill="{MINT}"/>
</svg>""")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    for mobile in (False, True):
        name = "profile-mobile.svg" if mobile else "profile.svg"
        (OUTPUT / name).write_text(profile(mobile), encoding="utf-8", newline="\n")
