"""Render the GitHub GraphQL contribution calendar from stdin."""
import json
import sys
from math import cos, sin, tau
from pathlib import Path

calendar = json.load(sys.stdin)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
weeks = calendar["weeks"]
total = int(calendar["totalContributions"])
if not 1 <= len(weeks) <= 54 or not all(w["contributionDays"] for w in weeks):
    raise ValueError("Invalid calendar")

colors = ["#1c2939", "#164a78", "#227bc4", "#58b9ff", "#87f6df"]
levels = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
cells = [(i, d["weekday"], levels.index(d["contributionLevel"]))
         for i, week in enumerate(weeks) for d in week["contributionDays"]]
active = [(i, day, level) for i, day, level in cells if level]
busy = len({i for i, _, _ in active})
svg = [f"""<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="354" viewBox="0 0 1180 354" role="img" aria-labelledby="title desc">
<title id="title">{total} contributions on {len(active)} active days over the past year</title>
<desc id="desc">Weeks run clockwise from north. Each ring represents a weekday, Sunday to Saturday from the center out. The calendar runs from oldest to newest.</desc>
<defs>
<radialGradient id="ocean"><stop stop-color="#133455"/><stop offset="1" stop-color="#091523"/></radialGradient>
<linearGradient id="beam" x2="0" y2="1"><stop stop-color="#58a6ff" stop-opacity="0"/><stop offset="1" stop-color="#58a6ff" stop-opacity=".48"/></linearGradient>
<style>
text {{font-family:Consolas,monospace}}
</style>
<linearGradient id="trail"><stop stop-color="#28adff" stop-opacity="0"/><stop offset="1" stop-color="#32eaff" stop-opacity=".52"/></linearGradient>
<radialGradient id="flare"><stop stop-color="white"/><stop offset=".25" stop-color="#70fff3" stop-opacity=".85"/><stop offset="1" stop-color="#00cfff" stop-opacity="0"/></radialGradient>
<clipPath id="field"><rect x="386" y="150" width="765" height="138"/></clipPath>
</defs>
<rect x="1" y="1" width="1178" height="352" rx="18" fill="#0d1117" stroke="#303d4e" stroke-width="2"/>
<path fill="#151e2a" d="M2 46V18Q2 2 18 2H1162Q1178 2 1178 18V46Z"/>
<path stroke="#29394d" d="M2 46H1178 M306 68V332 M337 145H1144"/>
"""]
add = svg.append

def label(x, y, value, size=16, color="#9baec4", weight=400):
    add(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}">{value}</text>')

def dot(x, y, r, color):
    add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{color}"/>')

for i, color in enumerate(["#ff5f56", "#ffbd2e", "#27c93f"]):
    dot(26+i*20, 24, 6, color)
label(96, 30, "sarthak1developer", 17, "#58a6ff", 700)
label(282, 30, "~/contributions", 17)
dot(1006, 24, 5, "#67e8c1")
label(1022, 30, "PAST YEAR", 17, "#83eaca", 700)

dot(157, 198, 119, "url(#ocean)")
add('<g fill="none" stroke="#254766">')
for r in range(24, 115, 15):
    add(f'<circle cx="157" cy="198" r="{r}"/>')
for angle in range(0, 360, 6):
    edge = 70 if angle % 30 == 0 else 74
    end = 198 if angle % 45 == 0 else 79
    add(f'<path transform="rotate({angle} 157 198)" d="M157 {edge}V{end}"/>')
add('</g>')
for week, day, level in active:
    angle = tau * week / len(weeks)
    r = 24 + 15*day
    x, y = 157+r*sin(angle), 198-r*cos(angle)
    dot(x, y, 5.6, colors[level]+"33")
    dot(x, y, 3.1, colors[level])
add("""<g id="sweep" transform="rotate(-90 157 198)">
<animateTransform attributeName="transform" type="rotate" from="-90 157 198" to="270 157 198" dur="8s" repeatCount="indefinite"/>
<path d="M157 198l60 -103A119 119 0 0 1 276 198Z" fill="url(#beam)"/>
<path d="M157 198H276" stroke="#acffff" stroke-width="2.5"/></g>""")
dot(157, 198, 16, "url(#flare)")
add('<circle cx="157" cy="198" fill="none" stroke="#55dfff"><animate attributeName="r" values="4;116" dur="2s" repeatCount="indefinite"/><animate attributeName="opacity" values=".8;0" dur="2s" repeatCount="indefinite"/></circle>')
for x, value, name, color in [(338,total,"Contributions","#e6edf3"), (624,len(active),"Active days","#58a6ff"), (898,busy,"Active weeks","#87f6df")]:
    label(x, 100, value, 40, color, 700)
    label(x, 126, name, 17)
for day, name in [(1,"Mon"), (3,"Wed"), (5,"Fri")]:
    label(338, 183+14*day, name, 14)
for week, day, level in cells:
    x = 1144 - 14*(len(weeks)-week)
    add(f'<rect x="{x}" y="{172+14*day}" width="11.5" height="11.5" rx="2.6" fill="{colors[level]}"/>')
# A single eight-second clock drives the scanner, jet, and impact effects.
start = 1144 - 14*len(weeks) + 5.75
add(f"""<g clip-path="url(#field)"><g>
<animateTransform attributeName="transform" type="translate" from="{start} 0" to="1149.75 0" dur="8s" repeatCount="indefinite"/>
<rect x="-104" y="169" width="104" height="101" fill="url(#trail)" opacity=".55"/>
<path d="M0 162V277" stroke="#75ffff" stroke-width="2"/>
<path d="M-7 274L0 281L7 274" fill="none" stroke="#75ffff" stroke-width="2"/>
<g transform="translate(0 158)">
<path fill="url(#trail)" d="M-88 0L-9 -4V4Z"/>
<path fill="#c4fbff" stroke="#52caff" d="M16 0L2 -4L-10 -13L-7 -4L-14 -6L-11 0L-14 6L-7 4L-10 13L2 4Z"/>
<path fill="#127aba" d="M11 0L-6 -2V2Z"/>
<circle cx="-13" r="8" fill="url(#flare)"><animate attributeName="r" values="6;11;6" dur=".24s" repeatCount="indefinite"/></circle>
</g></g></g>""")
for week, day, level in active:
    phase = 8 * week / len(weeks) - 8
    angle = tau * week / len(weeks)
    radius = 24 + 15*day
    for x, y in [(157+radius*sin(angle),198-radius*cos(angle)), (start+14*week,177.75+14*day)]:
        timing = f'begin="{phase:.5f}s" dur="8s" repeatCount="indefinite"'
        add(f'<g transform="translate({x:.2f} {y:.2f})" opacity="0"><animate attributeName="opacity" values="1;.85;0;0" keyTimes="0;.025;.12;1" {timing}/>')
        dot(0, 0, 9+level*2, "url(#flare)")
        add(f'<circle fill="none" stroke="#8efff6" stroke-width="1.4"><animate attributeName="r" values="2;{10+level*3};24" keyTimes="0;.09;1" {timing}/></circle>')
        if level >= 3:
            add(f'<path stroke="#d9ffff" d="M-8 -8l-4 -4M8 8l4 4M-8 8l-4 4M8 -8l4 -4"><animateTransform attributeName="transform" type="scale" values=".3;1.6;2" keyTimes="0;.1;1" {timing}/></path>')
        add('</g>')
label(338, 309, "Oldest", 15)
add('<path d="M406 304h86m-6 -5 6 5 -6 5" stroke="#617993" fill="none"/>')
label(506, 309, "Latest", 15)
label(934, 309, "Less", 15)
for i, c in enumerate(colors):
    add(f'<rect x="{984+21*i}" y="297" width="14" height="14" rx="3" fill="{c}"/>')
label(1096, 309, "More", 15)
add("</svg>")
Path("assets/contribution-radar.svg").write_text("\n".join(svg), encoding="utf-8")
