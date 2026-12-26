"""Draws the stats card in assets/ from live GitHub data: dark and light, wide and phone.

Standard library only. Runs in .github/workflows/stats.yml with the built-in token.
"""
import json
import os
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parents[1] / "assets"
GLYPHS = json.loads((HERE / "glyphs.json").read_text())

THEMES = {
    "dark": dict(bg="#0c1b21", panel="#132a33", line="#2f5260", text="#e9f2f3",
                 muted="#93aeb6", sky="#62cbef", hot="#ffb454",
                 heat=["#17303a", "#1d5268", "#2a7d9c", "#45abd0", "#8adcf7"]),
    "light": dict(bg="#f1f6f7", panel="#ffffff", line="#b9cdd3", text="#0f252d",
                  muted="#4a656e", sky="#0b769b", hot="#c2570c",
                  heat=["#dde8eb", "#a9d6e5", "#61b2cd", "#1e86a9", "#0a5672"]),
}
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]

QUERY = """query($login: String!) { user(login: $login) {
  followers { totalCount }
  repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC,
               orderBy: {field: PUSHED_AT, direction: DESC}) {
    totalCount
    nodes { stargazerCount
      languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
        edges { size node { name } } } } }
  contributionsCollection { contributionCalendar { totalContributions
    weeks { contributionDays { contributionLevel weekday } } } }
} }"""


def width(s, size, font="mono"):
    g = GLYPHS[font]
    return sum(g.get(c, g["?"])[0] for c in s) * size / 1000


def text(s, x, y, size, fill, font="mono", anchor="start"):
    """Text as outlines, so it looks the same on every device."""
    g = GLYPHS[font]
    if anchor != "start":
        x -= width(s, size, font) * (1 if anchor == "end" else 0.5)
    out, pen, k = [], 0, size / 1000
    for c in s:
        adv, d = g.get(c, g["?"])
        if d:
            out.append(f'<path transform="translate({pen})" d="{d}"/>')
        pen += adv
    return (f'<g fill="{fill}" transform="translate({x:.2f} {y}) scale({k:.4f} {-k:.4f})">'
            + "".join(out) + "</g>")


def fetch(login, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"Bearer {token}", "User-Agent": "profile-stats"})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if body.get("errors"):
        raise SystemExit(body["errors"])
    return body["data"]["user"]


def summarise(user):
    repos, sizes = user["repositories"], {}
    for repo in repos["nodes"]:
        for e in repo["languages"]["edges"]:
            sizes[e["node"]["name"]] = sizes.get(e["node"]["name"], 0) + e["size"]
    total = sum(sizes.values()) or 1
    cal = user["contributionsCollection"]["contributionCalendar"]
    return dict(
        total=cal["totalContributions"], repos=repos["totalCount"],
        stars=sum(r["stargazerCount"] for r in repos["nodes"]),
        followers=user["followers"]["totalCount"],
        langs=[(n, s / total) for n, s in sorted(sizes.items(), key=lambda i: -i[1])[:5]],
        weeks=[[(d["weekday"], LEVELS.index(d["contributionLevel"]))
                for d in w["contributionDays"]] for w in cal["weeks"]])


def draw(data, t, phone=False):
    """data=None draws the empty state shown until the workflow has run once."""
    left, right = (24, 376) if phone else (36, 804)
    o = []
    counts = [(data["repos"], "repo", "repos"), (data["stars"], "star", "stars"),
              (data["followers"], "follower", "followers")] if data else []
    if not data:
        o.append(text("Stats load after the first workflow run", left, 70, 17 if phone else 24, t["text"], "display"))
    else:
        big = f'{data["total"]:,}'
        after = left + 12 + width(big, 50, "display")
        o.append(text(big, left, 64 if phone else 74, 50, t["text"], "display"))
        if phone:
            o.append(text("contributions,", after, 44, 14, t["muted"]))
            o.append(text("last 12 months", after, 63, 14, t["muted"]))
        else:
            o.append(text("contributions, last 12 months", after, 74, 14, t["muted"]))
    x = left if phone else right
    for n, one, many in counts if phone else counts[::-1]:
        label, num = one if n == 1 else many, f"{n:,}"
        if phone:
            o.append(text(num, x, 104, 20, t["text"], "display"))
            x += width(num, 20, "display") + 7
            o.append(text(label, x, 104, 13, t["muted"]))
            x += width(label, 13) + 20
        else:
            o.append(text(num, x, 54, 24, t["text"], "display", "end"))
            o.append(text(label, x, 74, 13, t["muted"], anchor="end"))
            x -= max(width(label, 13), width(num, 24, "display")) + 26

    weeks = data["weeks"][-53:] if data else [[(d, 0) for d in range(7)]] * 53
    top, step, cell, r = (128, 6.65, 5.5, 1.5) if phone else (104, 14.54, 11.8, 3)
    for i, week in enumerate(weeks):
        for day, level in week:
            o.append(f'<rect x="{left + i * step:.1f}" y="{top + day * step:.1f}" width="{cell}" '
                     f'height="{cell}" rx="{r}" fill="{t["heat"][level]}"/>')

    bar, row = (196, 233) if phone else (230, 271.5)
    langs = data["langs"] if data else []
    if langs:
        shades = [t["sky"], t["hot"], t["heat"][2], t["muted"], t["line"]]
        whole, x, lx = sum(s for _, s in langs), left, left
        o.append(f'<clipPath id="b"><rect x="{left}" y="{bar}" width="{right - left}" height="10" rx="5"/></clipPath>'
                 '<g clip-path="url(#b)">')
        for (_, s), c in zip(langs, shades):
            w = (right - left) * s / whole
            o.append(f'<rect x="{x:.1f}" y="{bar}" width="{w + .5:.1f}" height="10" fill="{c}"/>')
            x += w
        o.append("</g>")
        for (n, s), c in zip(langs, shades):
            label = f"{n} {s * 100:.0f}%" if s >= .01 else f"{n} <1%"
            if lx + 18 + width(label, 13) > right:
                if not phone:
                    break
                lx, row = left, row + 24
            o.append(f'<circle cx="{lx + 5:.1f}" cy="{row - 4.5}" r="5" fill="{c}"/>')
            o.append(text(label, lx + 18, row, 13, t["text"]))
            lx += 18 + width(label, 13) + 24
    w, h = (400, row + 25) if phone else (840, 310)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">\n'
            f'<rect width="{w}" height="{h}" rx="16" fill="{t["bg"]}"/>\n' + "\n".join(o) + "\n</svg>\n")


if __name__ == "__main__":
    stats = summarise(fetch(os.environ["PROFILE_LOGIN"], os.environ["GITHUB_TOKEN"]))
    for name, theme in THEMES.items():
        (ASSETS / f"stats-{name}.svg").write_text(draw(stats, theme))
        (ASSETS / f"stats-phone-{name}.svg").write_text(draw(stats, theme, phone=True))
