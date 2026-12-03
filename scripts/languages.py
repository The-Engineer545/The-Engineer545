"""Draw assets/languages.svg: the languages used across my public repos.

Counts the bytes of code GitHub reports for each repo I own (no forks,
no archived repos) and draws the top languages as an animated card.
Only uses the Python standard library, so the GitHub Action needs no installs.
"""

import json
import os
import urllib.request
from html import escape
from pathlib import Path

USER = os.environ.get("GH_USER", "The-Engineer545")
TOKEN = os.environ.get("GITHUB_TOKEN")
OUTPUT = Path(__file__).resolve().parent.parent / "assets" / "languages.svg"
TOP = 6

# GitHub's own colors for each language.
COLORS = {
    "C#": "#178600",
    "HTML": "#e34c26",
    "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6",
    "C++": "#f34b7d",
    "C": "#555555",
    "Python": "#3572A5",
    "CSS": "#563d7c",
    "Java": "#b07219",
    "SQL": "#e38c00",
    "TSQL": "#e38c00",
    "Shell": "#89e051",
    "PowerShell": "#012456",
    "Dockerfile": "#384d54",
}


def get_json(url):
    request = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    if TOKEN:
        request.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def count_languages():
    repos = get_json(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner")
    totals = {}
    for repo in repos:
        if repo["fork"] or repo["archived"]:
            continue
        for language, size in get_json(repo["languages_url"]).items():
            totals[language] = totals.get(language, 0) + size
    return totals


def draw(totals):
    total = sum(totals.values())
    ranked = sorted(totals.items(), key=lambda item: -item[1])[:TOP]
    rows = (len(ranked) + 1) // 2
    width, height = 495, 110 + rows * 28

    # One stacked bar, each piece grows in after the one before it.
    bar, x = [], 25.0
    for i, (language, size) in enumerate(ranked):
        piece = 445 * size / total
        color = COLORS.get(language, "#8b949e")
        bar.append(
            f'<rect class="piece" style="animation-delay:{0.15 * i:.2f}s" '
            f'x="{x:.2f}" y="62" width="{piece:.2f}" height="10" fill="{color}"/>'
        )
        x += piece

    legend = []
    for i, (language, size) in enumerate(ranked):
        column, row = i % 2, i // 2
        lx, ly = 25 + column * 225, 100 + row * 28
        color = COLORS.get(language, "#8b949e")
        percent = 100 * size / total
        legend.append(
            f'<g class="item" style="animation-delay:{0.6 + 0.12 * i:.2f}s" '
            f'transform="translate({lx},{ly})">'
            f'<circle cx="5" cy="-4" r="5" fill="{color}"/>'
            f'<text x="16" y="0" class="name">{escape(language)}</text>'
            f'<text x="200" y="0" class="pct" text-anchor="end">{percent:.1f}%</text></g>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title">
<title id="title">Most used languages in {escape(USER)}'s repositories</title>
<style>
  .title {{ font: 600 18px 'Segoe UI', Ubuntu, sans-serif; fill: #fe428e; }}
  .name {{ font: 400 13px 'Segoe UI', Ubuntu, sans-serif; fill: #a9fef7; }}
  .pct {{ font: 600 13px 'Segoe UI', Ubuntu, sans-serif; fill: #f8d847; }}
  .piece {{ transform-box: fill-box; transform-origin: left; transform: scaleX(0);
            animation: grow 0.6s ease-out forwards; }}
  .item {{ opacity: 0; animation: show 0.4s ease-out forwards; }}
  @keyframes grow {{ to {{ transform: scaleX(1); }} }}
  @keyframes show {{ to {{ opacity: 1; }} }}
</style>
<rect width="{width}" height="{height}" rx="6" fill="#141321"/>
<text x="25" y="38" class="title">Most used languages</text>
<clipPath id="round"><rect x="25" y="62" width="445" height="10" rx="5"/></clipPath>
<rect x="25" y="62" width="445" height="10" rx="5" fill="#2a2838"/>
<g clip-path="url(#round)">{''.join(bar)}</g>
{''.join(legend)}
</svg>
"""


if __name__ == "__main__":
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(draw(count_languages()), encoding="utf-8")
    print(f"Wrote {OUTPUT}")
