"""Draws the hero, XYNEXI card, project cards and tech stack into assets/.

The SVGs hold text as outlines, so wording can't be edited in them. Change it here, then run
    python3 .github/scripts/cards.py
Each piece has a dark and a light version. Wide ones also get a "-phone" version, because
their small text would shrink too far on a narrow screen. stats.py draws the GitHub stats.
"""
import json

from stats import ASSETS, HERE, THEMES, text, width

ICONS = json.loads((HERE / "icons.json").read_text())

NAME, ROLE, COMPANY = "Mehedi Hasan", "Senior AI / LLM Engineer", "XYNEXI"
PLACE, STATUS = "Dhaka, Bangladesh", "Open to remote"

STACK = [
    ("AI and LLM", ["LangGraph", "LangChain", "OpenAI", "Anthropic", "LiveKit", "TensorFlow", "scikit-learn"]),
    ("Backend and data", ["Python", "Django", "FastAPI", "PostgreSQL", "Redis"]),
    ("Frontend and DevOps", ["React", "JavaScript", "Docker", "Git"]),
]


# Shared pieces

def svg(w, h, t, body, style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">\n{style}'
            f'<rect width="{w}" height="{h}" rx="16" fill="{t["bg"]}"/>\n' + "\n".join(body) + "\n</svg>\n")


def box(x, y, w, h, t, r=10, stroke=1.75):
    return (f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r}" fill="{t["panel"]}" '
            f'stroke="{t["line"]}" stroke-width="{stroke}"/>')


def line(d, colour, w=1.75, extra=""):
    return f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{w}" stroke-linecap="round"{extra}/>'


def dot(x, y, r, colour, extra=""):
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{colour}"{extra}/>'


def arrow(x, y, colour):
    return line(f"M{x:g} {y:g}h13m-5-5 5 5-5 5", colour, 1.75, ' stroke-linejoin="round"')


# Animation: every loop lasts 9s and times are percentages of it

def pulse(name, *runs):
    """A dash that travels along its path during each (start, end) run."""
    off = "{opacity:0;stroke-dashoffset:15}"
    steps = "".join(f"{max(a - .01, 0):g}%{off}{a:g}%{{opacity:1;stroke-dashoffset:15}}"
                    f"{b:g}%{{opacity:1;stroke-dashoffset:-101}}{b + .01:g}%{off}" for a, b in runs)
    return f"@keyframes {name}{{0%{off}{steps}100%{off}}}.{name}{{animation-name:{name}}}"


def glow(name, *runs):
    """Something that lights up during each (start, end) run."""
    steps = "".join(f"{max(a - 1, 0):g}%{{opacity:0}}{a:g}%,{b:g}%{{opacity:1}}{b + 2:g}%{{opacity:0}}" for a, b in runs)
    return f"@keyframes {name}{{{steps}100%{{opacity:0}}}}.{name}{{animation-name:{name}}}"


def style(rules):
    return ("<style>.p{fill:none;stroke-width:3;stroke-linecap:round;stroke-dasharray:14 200;stroke-dashoffset:15;opacity:0}"
            ".g{opacity:0}.p,.g{animation:9s linear infinite}" + "".join(rules)
            + "@media (prefers-reduced-motion:reduce){.p,.g{animation:none}}</style>\n")


# Hero: a request runs through an agent graph, fails its evals once, then gets a reply

HERO_MOTION = style([
    pulse("ask", (0, 6)), pulse("retry", (37, 53)), pulse("answer", (82, 88)),
    pulse("out0", (9, 19), (57, 66)), pulse("out1", (9, 19)), pulse("out2", (9, 19)),
    pulse("in0", (23, 33), (69, 78)), pulse("in1", (23, 33)), pulse("in2", (23, 33)),
    glow("request", (0, 3)), glow("planner", (6, 10), (53, 57)), glow("evals", (33, 37), (78, 82)),
    glow("retrieval", (19, 23), (66, 69)), glow("tools", (19, 23)), glow("voice", (19, 23)), glow("reply", (88, 97)),
])


def node(label, x, y, w, h, t, r=10):
    cx, base = x + w / 2, y + h / 2 + 5
    return (box(x, y, w, h, t, r) + text(label, cx, base, 15, t["text"], anchor="middle")
            + f'<g class="g {label}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{t["hot"]}"/>'
            + text(label, cx, base, 15, t["bg"], anchor="middle") + "</g>")


def hero(t, phone=False):
    workers = ["retrieval", "tools", "voice"]
    if phone:
        size, mid = (400, 512), 184
        now = "Currently at "
        o = [text(NAME, 22, 70, 56, t["text"], "display"), text(ROLE, 24, 106, 23, t["sky"], "display"),
             text(now, 24, 136, 23, t["muted"], "display"),
             text(COMPANY, 24 + width(now, 23, "display"), 136, 23, t["hot"], "display"),
             text(f"{PLACE}, {STATUS.lower()}", 24, 164, 14, t["muted"])]
        edges = {"ask": f"M{mid} 228V250", "answer": f"M{mid} 428V450",
                 "retry": "M234 409H348Q366 409 366 391V287Q366 269 348 269H240"}
        for i in range(3):
            x = 74 + i * 110
            edges[f"out{i}"] = f"M{mid} 288C{mid} 305 {x} 303 {x} 320"
            edges[f"in{i}"] = f"M{x} 358C{x} 375 {mid} 373 {mid} 390"
        tip = "M248 264l-8 5 8 5"
        nodes = [("request", 134, 190, 100, 38, 19), ("planner", 128, 250, 112, 38, 10),
                 *[(w, 24 + i * 110, 320, 100, 38, 10) for i, w in enumerate(workers)],
                 ("evals", 134, 390, 100, 38, 10), ("reply", 142, 450, 84, 38, 19)]
        label = [text("score too low,", 250, 432, 13, t["muted"]), text("try again", 250, 449, 13, t["muted"])]
    else:
        size = (840, 412)
        role, now = ROLE + ",", " currently at "
        x = 36 + width(role, 24, "display")
        o = [text(NAME, 33, 92, 72, t["text"], "display"), text(role, 36, 130, 24, t["sky"], "display"),
             text(now, x, 130, 24, t["muted"], "display"),
             text(COMPANY, x + width(now, 24, "display"), 130, 24, t["hot"], "display"),
             text(PLACE, 804, 62, 14, t["muted"], anchor="end"), text(STATUS, 804, 84, 14, t["muted"], anchor="end")]
        edges = {"ask": "M128 290H178", "answer": "M670 290H724",
                 "retry": "M622 268V196Q622 178 604 178H248Q230 178 230 196V268"}
        for i in range(3):
            y = 226 + i * 64
            edges[f"out{i}"] = f"M282 290C320 290 320 {y} 358 {y}"
            edges[f"in{i}"] = f"M498 {y}C536 {y} 536 290 574 290"
        tip = "M225 260l5 8 5-8"
        nodes = [("request", 36, 268, 92, 44, 22), ("planner", 178, 268, 104, 44, 10),
                 *[(w, 358, 204 + i * 64, 140, 44, 10) for i, w in enumerate(workers)],
                 ("evals", 574, 268, 96, 44, 10), ("reply", 724, 268, 80, 44, 22)]
        label = [f'<rect x="324" y="166" width="208" height="24" fill="{t["bg"]}"/>',
                 text("score too low, try again", 428, 182.5, 13, t["muted"], anchor="middle")]
    o += [line(d, t["line"], extra=' stroke-dasharray="5 6"' if k == "retry" else "") for k, d in edges.items()]
    o.append(line(tip, t["line"]))
    o += [f'<path class="p {k}" pathLength="100" d="{d}" stroke="{t["hot"]}"/>' for k, d in edges.items()]
    o += label + [node(n, x, y, w, h, t, r) for n, x, y, w, h, r in nodes]
    return svg(*size, t, o, HERO_MOTION)


# XYNEXI: each line is a buyer, and only the qualified ones reach the sales team

STAGES = ["identify", "engage", "qualify", "deliver"]
LANES = [0, 1, 0, 2, 3, 1, 0, 3, 2, 1, 0]  # the stage each line ends at
STARTS = [2, 24, 44, 12, 0, 52, 30, 40, 58, 6, 66]
XYNEXI_MOTION = style(
    [pulse(f"b{i}", (s, s + 9 * (n + 1))) for i, (s, n) in enumerate(zip(STARTS, LANES))]
    + [glow(f"w{i}", (s + 36, s + 48)) for i, (s, n) in enumerate(zip(STARTS, LANES)) if n == 3])


def funnel(t, left, stops, top, gap):
    bottom = top + gap * (len(LANES) - 1)
    under, over = [], []
    for i, stage in enumerate(LANES):
        y, x, won = top + i * gap, stops[stage], stage == 3
        under.append(line(f"M{left} {y:g}H{x}", t["sky"] if won else t["line"]))
        under.append(f'<path class="p b{i}" pathLength="100" d="M{left} {y:g}H{x}" stroke="{t["hot"]}"/>')
        if won:
            over.append(dot(x, y, 14, t["hot"], f' fill-opacity=".3" class="g w{i}"'))
        over.append(dot(x, y, 7 if won else 3.5, t["hot"] if won else t["muted"]))
    gates = [box(x - 8, top - 14, 16, bottom - top + 28, t, 8) for x in stops[:3]]
    names = [text(s, x, bottom + 38, 13, t["text"] if s == "deliver" else t["muted"], anchor="middle")
             for s, x in zip(STAGES, stops)]
    return under + gates + over + names


def xynexi(t, phone=False):
    about = ["Reasoning agents that identify,", "engage and qualify buyers, then",
             "deliver ready-to-buy customers", "to sales teams."]
    x = 24 if phone else 36
    o = [text("Currently at", x, 46 if phone else 54, 14, t["muted"]),
         text(COMPANY, x - 2, 98 if phone else 108, 58, t["text"], "display"),
         text("AI go-to-market platform", x, 130 if phone else 141, 20, t["sky"], "display")]
    o += [text(s, x, (160 if phone else 172) + i * 20, 14, t["muted"]) for i, s in enumerate(about)]
    if phone:
        o += funnel(t, 24, [84, 172, 260, 346], 268, 13)
        site, size = (24, 474), (400, 498)
    else:
        o += funnel(t, 408, [484, 580, 676, 774], 61, 14.5)
        site, size = (36, 270), (840, 294)
    o += [text("xynexi.com", *site, 14, t["sky"]), arrow(site[0] + 94, site[1] - 5, t["sky"])]
    return svg(*size, t, o, XYNEXI_MOTION)


# Project cards, drawn at a fixed width so they wrap on narrow screens

def orchestrator(t):
    o = []
    for y, label in ((37, "research"), (67, "SQL"), (97, "code")):
        o += [line(f"M64 67C96 67 96 {y} 128 {y}", t["sky"]), box(128, y - 12, 120, 24, t, 7, 1.25),
              text(label, 188, y + 4, 12, t["text"], anchor="middle")]
    return o + [f'<rect x="26" y="48" width="38" height="38" rx="10" fill="{t["sky"]}"/>',
                *[dot(x, 67, 2.5, t["bg"]) for x in (37, 45, 53)]]


def rag(t):
    o = [text("dense", 24, 36, 12, t["muted"]), text("BM25", 24, 84, 12, t["muted"])]
    for y, colour, sizes in ((44, "sky", (62, 46, 30)), (92, "hot", (54, 62, 24))):
        o += [f'<rect x="24" y="{y + i * 8}" width="{w}" height="5" rx="2.5" fill="{t[colour]}"/>' for i, w in enumerate(sizes)]
        o.append(line(f"M98 {y + 10}C124 {y + 10} 118 70 146 70", t["line"]))
    ranked = [("sky", 90), ("hot", 78), ("sky", 62), ("hot", 46), ("sky", 32)]
    return o + [f'<rect x="158" y="{43 + i * 12}" width="{w}" height="7" rx="3.5" fill="{t[c]}"/>' for i, (c, w) in enumerate(ranked)]


def gateway(t):
    return [*[line(f"M24 {y}H52", t["line"]) for y in (51, 67, 83)],
            line("M124 53H146M170 53H188", t["line"]), line("M124 81H188", t["sky"], 2.25),
            box(52, 37, 72, 60, t), text("gateway", 88, 71, 13, t["text"], anchor="middle"),
            line("M146 53L165 40", t["hot"], 2.25), dot(146, 53, 3.5, t["hot"]), dot(170, 53, 3.5, t["hot"]),
            text("primary", 197, 57, 12, t["muted"]), text("backup", 197, 85, 12, t["text"])]


PROJECTS = [
    (orchestrator, ["Enterprise Multi-Agent", "Orchestrator"],
     ["Research, SQL and", "code-execution agents", "working as one system"]),
    (rag, ["Distributed", "Hybrid RAG"],
     ["Qdrant dense search and BM25,", "merged with Reciprocal Rank", "Fusion"]),
    (gateway, ["Distributed", "LLM Gateway"],
     ["Rate limiting, semantic", "caching and circuit breakers"]),
]


def project(t, sketch, title, about):
    o = sketch(t)
    o += [text(s, 24, 152 + i * 22, 18, t["text"], "display") for i, s in enumerate(title)]
    o += [text(s, 24, 202 + i * 18, 12.5, t["muted"]) for i, s in enumerate(about)]
    o += [text("Case study", 24, 274, 13, t["sky"]), arrow(112, 269.5, t["sky"])]
    return svg(272, 296, t, o)


# Tech stack

def stack(t, phone=False):
    w, x0 = (400, 24) if phone else (840, 36)
    o, y = [], 46
    for title, names in STACK:
        o.append(text(title, x0, y, 19, t["text"], "display"))
        rows = [names]
        if phone:  # threes, then pairs, so no tile is left on its own
            first = 3 if len(names) % 2 else 2
            rows = [names[:first]] + [names[i:i + 2] for i in range(first, len(names), 2)]
        y += 16
        for row in rows:
            tile = (w - 2 * x0 - 8 * (len(row) - 1)) / len(row)
            for i, name in enumerate(row):
                x = x0 + i * (tile + 8)
                o += [box(round(x, 1), y, round(tile, 1), 84, t, 10, 1),
                      f'<path transform="translate({x + tile / 2 - 14:.1f} {y + 14}) scale(1.1667)" fill="{t["sky"]}" d="{ICONS[name]}"/>',
                      text(name, x + tile / 2, y + 68, 12.5, t["text"], anchor="middle")]
            y += 92
        y += 30
    return svg(w, y - 38 + x0, t, o)


if __name__ == "__main__":
    for theme, t in THEMES.items():
        for draw in (hero, xynexi, stack):
            (ASSETS / f"{draw.__name__}-{theme}.svg").write_text(draw(t))
            (ASSETS / f"{draw.__name__}-phone-{theme}.svg").write_text(draw(t, phone=True))
        for sketch, title, about in PROJECTS:
            (ASSETS / f"project-{sketch.__name__}-{theme}.svg").write_text(project(t, sketch, title, about))
