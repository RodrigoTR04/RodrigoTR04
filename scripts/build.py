#!/usr/bin/env python3
"""Sound Test profile: builds assets/*.svg and README.md from data/stats.json.

Every panel is drawn on a 280-unit-wide canvas and scaled 3x, so 1 unit = one chunky pixel.
Text uses the built-in 5x7 bitmap font below. Run: python3 scripts/build.py
"""
import datetime as dt, json, math, os, random, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
USER = "RodrigoTR04"
W = 280
MON3 = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
DOW = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"]

# ── things you may want to edit ──────────────────────────────────────────────
PROFILE = dict(name="RODRIGO", klass="SYSTEMS HACKER",
               focus=["LINUX FP DRIVERS", "KDE PLASMA MODS", "RETRO + EMU TOOLS", "PKMN DATA TOOLS",
                      "AI DEV TOOLING", "MINI SIEM / SECOPS", "ENGINEERING APPS"])
FOCUS_SHORT = ["LINUX DRIVERS", "KDE PLASMA", "RETRO + EMU", "PKMN DATA", "AI TOOLING", "SECOPS", "ENGINEERING"]
PROJ = [  # repo, title, short, one-liner (max 28 chars)
    ("killer-instinct-gold-n64", "KI GOLD DECOMP", "N64 DECOMP", "BYTE-EXACT N64 DECOMPILATION"),
    ("goodix-55b4", "GOODIX 55B4", "FP DRIVER", "FINGERPRINT DRIVER FOR LINUX"),
    ("detect-dash", "DETECT-DASH", "MINI SIEM", "LOCAL MINI SIEM + LIVE DASH"),
    ("music-library", "MUSIC LIBRARY", "TAG BROWSER", "BROWSE MUSIC BY TAGS + ART"),
    ("cc3dsfs-but-with-a-UI", "CC3DSFS RUST", "3DS VIEWER", "3DS CAPTURE VIEWER IN RUST"),
    ("pokefinder", "POKEFINDER", "DEX LOOKUP", "STATS, MOVES + ENCOUNTERS"),
]

# ── data ─────────────────────────────────────────────────────────────────────
D = json.load(open(os.path.join(ROOT, "data", "stats.json")))
S = dict(PROFILE, **{k: D[k] for k in ("year", "contrib_year", "contrib_all", "streak", "active_days", "best_day",
                                         "repos", "prs", "issues", "langs")})
DAYS = [tuple(x) for x in D["days"]]
TODAY = D["today"]
_start = dt.date(S["year"], 1, 1)
YEARLEN = (dt.date(S["year"] + 1, 1, 1) - _start).days
ELAPSED = len(DAYS)
MONTHS = [0] * 12
for _d, _c in DAYS:
    MONTHS[int(_d[5:7]) - 1] += _c
_sun = _start - dt.timedelta(days=(_start.weekday() + 1) % 7)
WEEKS = [0] * (((dt.date(S["year"], 12, 31) - _sun).days // 7) + 1)
WD = [0] * 7
for _d, _c in DAYS:
    _dd = dt.date.fromisoformat(_d)
    WEEKS[(_dd - _sun).days // 7] += _c
    WD[(_dd.weekday() + 1) % 7] += _c
SUMMER = MONTHS[6] + MONTHS[7]
LANGB = D["langbytes"]
LC = {"C": "#a8a8c8", "PYTHON": "#f8d038", "TYPESCRIPT": "#40a0f8", "JAVASCRIPT": "#f8e870", "RUST": "#f89048",
      "C#": "#b070f0", "GO": "#58d8e8", "HTML": "#f07048", "CSS": "#a080f0", "SHELL": "#88e058", "SLINT": "#4890f8",
      "C++": "#f05888", "JAVA": "#e8a058", "KOTLIN": "#c070f8", "OTHER": "#787890"}
LSHORT = {"PYTHON": "PY", "TYPESCRIPT": "TS", "JAVASCRIPT": "JS", "RUST": "RS", "SHELL": "SH", "KOTLIN": "KT", "OTHER": "ETC"}
LANGC = LC
LMAX = max([v for _, v in S["langs"]] + [1])


def lcol(k):
    return LC.get(k, "#787890")


def lshort(k):
    return LSHORT.get(k, k[:5])


def poly(pts, fill, attrs=""):
    return f'<polygon points="{" ".join(f"{x:g},{y:g}" for x, y in pts)}" fill="{fill}" {attrs}/>'


# ── 5x7 bitmap font ───────────────────────────────────────────────────────────
_F = """
A .###. #...# #...# ##### #...# #...# #...#
B ####. #...# #...# ####. #...# #...# ####.
C .###. #...# #.... #.... #.... #...# .###.
D ####. #...# #...# #...# #...# #...# ####.
E ##### #.... #.... ####. #.... #.... #####
F ##### #.... #.... ####. #.... #.... #....
G .###. #...# #.... #.### #...# #...# .####
H #...# #...# #...# ##### #...# #...# #...#
I .###. ..#.. ..#.. ..#.. ..#.. ..#.. .###.
J ..### ...#. ...#. ...#. #..#. #..#. .##..
K #...# #..#. #.#.. ##... #.#.. #..#. #...#
L #.... #.... #.... #.... #.... #.... #####
M #...# ##.## #.#.# #.#.# #...# #...# #...#
N #...# #...# ##..# #.#.# #..## #...# #...#
O .###. #...# #...# #...# #...# #...# .###.
P ####. #...# #...# ####. #.... #.... #....
Q .###. #...# #...# #...# #.#.# #..#. .##.#
R ####. #...# #...# ####. #.#.. #..#. #...#
S .#### #.... #.... .###. ....# ....# ####.
T ##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..
U #...# #...# #...# #...# #...# #...# .###.
V #...# #...# #...# #...# #...# .#.#. ..#..
W #...# #...# #...# #.#.# #.#.# #.#.# .#.#.
X #...# #...# .#.#. ..#.. .#.#. #...# #...#
Y #...# #...# .#.#. ..#.. ..#.. ..#.. ..#..
Z ##### ....# ...#. ..#.. .#... #.... #####
0 .###. #...# #..## #.#.# ##..# #...# .###.
1 ..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.
2 .###. #...# ....# ...#. ..#.. .#... #####
3 ##### ...#. ..#.. ...#. ....# #...# .###.
4 ...#. ..##. .#.#. #..#. ##### ...#. ...#.
5 ##### #.... ####. ....# ....# #...# .###.
6 ..##. .#... #.... ####. #...# #...# .###.
7 ##### ....# ...#. ..#.. .#... .#... .#...
8 .###. #...# #...# .###. #...# #...# .###.
9 .###. #...# #...# .#### ....# ...#. .##..
. ..... ..... ..... ..... ..... .##.. .##..
, ..... ..... ..... ..... .##.. ..#.. .#...
: ..... .##.. .##.. ..... .##.. .##.. .....
! ..#.. ..#.. ..#.. ..#.. ..#.. ..... ..#..
? .###. #...# ....# ...#. ..#.. ..... ..#..
- ..... ..... ..... ##### ..... ..... .....
/ ....# ....# ...#. ..#.. .#... #.... #....
+ ..... ..#.. ..#.. ##### ..#.. ..#.. .....
% ##..# ##..# ...#. ..#.. .#... #..## #..##
> .#... .##.. .###. .#### .###. .##.. .#...
< ...#. ..##. .###. ####. .###. ..##. ...#.
( ...#. ..#.. .#... .#... .#... ..#.. ...#.
) .#... ..#.. ...#. ...#. ...#. ..#.. .#...
# .#.#. ##### .#.#. .#.#. .#.#. ##### .#.#.
* ..#.. ..#.. ##### .###. .###. .#.#. #...#
= ..... ..... ##### ..... ##### ..... .....
@ ..... .#.#. ##### ##### .###. ..#.. .....
x ..... ..... #...# .#.#. ..#.. .#.#. #...#
& .##.. #..#. #.#.. .#... #.#.# #..#. .##.#
' ..#.. ..#.. .#... ..... ..... ..... .....
~ ..... ..... ..... ..#.. ..... ..... .....
| ..#.. ..#.. ..#.. ..#.. ..#.. ..#.. ..#..
"""
FONT = {}
for line in _F.strip().splitlines():
    k, *rows = line.split()
    FONT[k] = rows


def tw(s, sc=1):
    return len(s) * 6 * sc - sc


def tpath(s, x, y, sc=1):
    """Path data for string s, top-left at (x, y)."""
    d = []
    for i, ch in enumerate(s):
        if ch != "x":
            ch = ch.upper()
        g = FONT.get(ch)
        if not g:
            continue
        gx = x + i * 6 * sc
        for r, row in enumerate(g):
            c = 0
            while c < 5:
                if row[c] == "#":
                    e = c
                    while e < 5 and row[e] == "#":
                        e += 1
                    d.append(f"M{gx + c * sc:g} {y + r * sc:g}h{(e - c) * sc:g}v{sc:g}h-{(e - c) * sc:g}z")
                    c = e
                else:
                    c += 1
    return "".join(d)


def text(s, x, y, fill="#fff", sc=1, shadow=None, outline=None, anchor="start", attrs=""):
    if anchor == "middle":
        x = x - tw(s, sc) / 2
    elif anchor == "end":
        x = x - tw(s, sc)
    x, y = round(x), round(y)
    d = tpath(s, x, y, sc)
    out = []
    if outline:
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (-1, 1), (1, -1)]:
            out.append(f'<path d="{d}" fill="{outline}" transform="translate({dx} {dy})"/>')
    if shadow:
        out.append(f'<path d="{d}" fill="{shadow}" transform="translate(1 1)"/>')
    out.append(f'<path d="{d}" fill="{fill}" {attrs}/>')
    return "".join(out)


def R(x, y, w, h, fill, attrs=""):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{fill}" {attrs}/>'




def bands(x, y, w, h, colors):
    """Stepped (HDMA-style) vertical gradient."""
    n = len(colors)
    out = []
    for i, c in enumerate(colors):
        y0 = y + round(h * i / n)
        y1 = y + round(h * (i + 1) / n)
        out.append(R(x, y0, w, y1 - y0, c))
    return "".join(out)




def wrap(s, n):
    out, cur = [], ""
    for w_ in s.split():
        if len(cur) + len(w_) + (1 if cur else 0) > n:
            out.append(cur)
            cur = w_
        else:
            cur = (cur + " " + w_).strip()
    return out + [cur] if cur else out


_RECT = re.compile(r'<rect x="([-\d.]+)" y="([-\d.]+)" width="([\d.]+)" height="([\d.]+)" fill="(#\w+)" ?/>')
_TOK = re.compile(r'<rect x="[-\d.]+" y="[-\d.]+" width="[\d.]+" height="[\d.]+" fill="#\w+" ?/>|<[^>]+>|[^<]+')


def merge_rects(body):
    """Merge plain same-colour rects into one path per colour without changing paint order."""
    out, groups = [], []

    def flush():
        for col, rs in groups:
            d = "".join(f"M{x:g} {y:g}h{w:g}v{h:g}h{-w:g}z" for x, y, w, h in rs)
            out.append(f'<path fill="{col}" d="{d}"/>' if len(rs) > 1 else f'<rect x="{rs[0][0]:g}" y="{rs[0][1]:g}" width="{rs[0][2]:g}" height="{rs[0][3]:g}" fill="{col}"/>')
        groups.clear()

    for tok in _TOK.findall(body):
        m = _RECT.fullmatch(tok)
        if not m:
            flush()
            out.append(tok)
            continue
        x, y, w, h = map(float, m.groups()[:4])
        col = m.group(5)
        r = (x, y, w, h)
        target = None
        for gi in range(len(groups) - 1, -1, -1):
            gc, rs = groups[gi]
            if gc == col:
                target = gi
                break
            if any(x < a + c and a < x + w and y < b + d and b < y + h for a, b, c, d in rs):
                break
        if target is None:
            groups.append((col, [r]))
        else:
            groups[target][1].append(r)
    flush()
    return "".join(out)


PLAY_SECONDS = 30  # animations run about this long after the page loads, then stop (no CPU at rest)


def finite(css):
    def sub(m):
        dur = float(m.group(2))
        return f"{m.group(1)}{max(1, round(PLAY_SECONDS / dur))} both"
    return re.sub(r"(animation:[\w-]+ ([\d.]+)s [^;}]*?)infinite", sub, css)


def doc(w, h, body, css="", desc="", defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w * 3}" height="{h * 3}" viewBox="0 0 {w} {h}" '
            f'shape-rendering="crispEdges" role="img" aria-label="{desc}"><title>{desc}</title>'
            f"<defs>{defs}</defs><style>{finite(css)}"
            "@media (prefers-reduced-motion: reduce){*{animation:none!important}}</style>"
            f"{merge_rects(body)}</svg>")


def disc(cx, cy, r, c):
    o = []
    for dy in range(-r, r + 1):
        hw = int(math.sqrt(max(0, r * r - dy * dy)) + .3)
        o.append(R(cx - hw, cy + dy, 2 * hw + 1, 1, c))
    return "".join(o)


def ring(cx, cy, r, c, gaps=()):
    o = []
    for a in range(0, 360, 6):
        if any(g0 <= a < g1 for g0, g1 in gaps):
            continue
        x, y = round(cx + r * math.cos(math.radians(a))), round(cy + r * math.sin(math.radians(a)))
        o.append((x, y))
    return "".join(R(x, y, 1, 1, c) for x, y in sorted(set(o)))


def mix(repo):
    b = LANGB[repo]
    tot = sum(b.values())
    out, other = [], 0
    for k, v in sorted(b.items(), key=lambda t: -t[1]):
        if v / tot >= .04:
            out.append((k, v / tot))
        else:
            other += v / tot
    if other > .005:
        out.append(("OTHER", other))
    return out, tot


def size_s(n):
    return f"{n / 1e6:.1f} MB" if n >= 1e6 else f"{round(n / 1e3)} KB"


def screw(x, y):
    return disc(x, y, 2, "#7a7a84") + R(x - 1, y, 3, 1, "#3a3a44") + R(x - 1, y - 2, 1, 1, "#d8d8e0")


def metal(h, edge=True):
    b = [R(0, 0, W, h, "#18181c"), R(2, 0 if not edge else 2, W - 4, h - (2 if not edge else 4), "#9a9aa4"),
         R(3, 1 if not edge else 3, W - 6, h - (2 if not edge else 6), "#c8c8d0")]
    for y in range(4, h - 3, 3):
        b.append(R(4, y, W - 8, 1, "#c0c0c8"))
    return "".join(b)


def lcd(x, y, w, h):
    o = R(x, y, w, h, "#202a1c") + R(x + 1, y + 1, w - 2, h - 2, "#0e1a10")
    return o + "".join(R(x + 1, gy, w - 2, 1, "#0a140c") for gy in range(y + 2, y + h - 1, 2))


# ═════════════════════════════════════════════════════════════════════════════
# SOUND TEST
# ═════════════════════════════════════════════════════════════════════════════
def st_deck():
    H = 70
    b, css, defs = [metal(H)], [], []
    for x, y in [(8, 8), (W - 9, 8), (8, H - 9), (W - 9, H - 9)]:
        b.append(screw(x, y))
    b.append(text(S["name"], 16, 9, "#f8f8fc", sc=2) + text(S["name"], 16, 8, "#3a3a48", sc=2))
    b.append(text("SOUND TEST", 16, 27, "#5a5a6a") + text(f"VOL. {S['year']}", 80, 27, "#8a8a98"))
    # scrolling marquee
    msg = ("NOW PLAYING ~ " + S["klass"] + " ~ LINUX DRIVERS ~ KDE PLASMA MODS ~ RETRO DECOMPS ~ "
           "PKMN DATA ~ AI DEV TOOLING ~ SECOPS ~ " + f"{S['contrib_year']} CONTRIBUTIONS IN {S['year']} ~ ")
    mx, my, mw, mh = 14, 39, 146, 17
    b.append(lcd(mx, my, mw, mh))
    defs.append(f'<clipPath id="mq"><rect x="{mx + 2}" y="{my}" width="{mw - 4}" height="{mh}"/></clipPath>')
    L = len(msg) * 6
    b.append(f'<g clip-path="url(#mq)"><g class="mq">{text(msg, mx + 4, my + 5, "#98f088")}{text(msg, mx + 4 + L, my + 5, "#98f088")}</g></g>')
    css.append(f".mq{{animation:mq {len(msg) * .25:g}s steps({len(msg)}) infinite}}@keyframes mq{{to{{transform:translateX(-{L}px)}}}}")
    # two analog VU meters
    for k, (x, lab, val) in enumerate([(170, str(S["year"]), S["contrib_year"]), (222, "ALL", S["contrib_all"])]):
        y, w, h = 10, 46, 34
        b.append(R(x, y, w, h, "#3a3a44") + R(x + 1, y + 1, w - 2, h - 2, "#f0e6c0") + R(x + 1, y + 1, w - 2, 2, "#fff8dc"))
        cx, cy, r = x + w // 2, y + h - 4, 22
        for a in range(-50, 51, 10):
            rad = math.radians(a - 90)
            px, py = cx + r * math.cos(rad), cy + r * math.sin(rad)
            b.append(R(round(px), round(py), 1, 2 if a % 20 == 10 else 1, "#e03030" if a >= 20 else "#3a3028"))
        b.append(text("VU", cx, y + 15, "#8a7a58", anchor="middle"))
        b.append(f'<line class="nd{k}" x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy - r + 2}" stroke="#202020" stroke-width="1" shape-rendering="auto"/>')
        b.append(R(cx - 2, cy - 1, 5, 3, "#3a3a44"))
        kf = "".join(f"{p}%{{transform:rotate({a}deg)}}" for p, a in zip(range(0, 101, 10), random.Random(k).choices(range(-40, 36), k=11)))
        css.append(f".nd{k}{{transform-origin:{cx}px {cy}px;animation:nd{k} 10s steps(1) infinite}}@keyframes nd{k}{{{kf}}}")
        b.append(text(lab, cx - 2, y + h + 3, "#4a4a58", anchor="middle"))
        b.append(lcd(x + 4, y + h + 12, w - 8, 11 - 0) + text(f"{val:04d}", cx, y + h + 14, "#98f088", anchor="middle"))
    b.append(R(W - 23, 10, 5, 5, "#300808") + R(W - 22, 11, 3, 3, "#f83030", 'class="led"'))
    css.append(".led{animation:ld 2s steps(1) infinite}@keyframes ld{50%{opacity:.25}}")
    return doc(W, H, "".join(b), "".join(css), f"{S['name'].title()} sound test, volume {S['year']}", "".join(defs))


def st_console():
    H = 190
    b, css = [metal(H)], []
    b.append(text("CH 1 ~ PIANO ROLL", 10, 6, "#5a5a6a") + text("1 NOTE = 1 DAY", W - 10, 6, "#8a8a98", anchor="end"))
    lx, ly, lw, lh = 8, 15, 264, 98
    b.append(lcd(lx, ly, lw, lh))
    ry, lane, lanes = ly + 14, 11, 7
    keys = []
    for k in range(lanes):
        y = ry + (lanes - 1 - k) * lane
        keys.append(R(lx + 3, y, 14, lane - 1, "#d8e8d0") + R(lx + 3, y + lane - 2, 14, 1, "#90a890"))
        if k % 2 == 0:
            keys.append(R(lx + 3, y + 3, 8, 5, "#0e1a10"))
        b.append(R(lx + 18, y, lw - 21, lane - 1, "#12261a" if k % 2 else "#0e1e14"))
    b.extend(keys)
    x0, xw = lx + 20, lw - 24
    for m in range(12):
        x = x0 + (dt.date(S["year"], m + 1, 1) - _start).days * xw / YEARLEN
        b.append(R(round(x), ry - 1, 1, lanes * lane + 1, "#2c4a30") + text(f"{m + 1:02d}", round(x) + 2, ly + 4, "#4c8a50"))

    def lane_of(c):
        return 0 if c <= 0 else min(6, int(math.log2(c)))

    cols = ["#3cb858", "#48c860", "#58d868", "#70e878", "#98f088", "#c8f8a0", "#f8f8c8"]
    seq = [(d, c) for d, c in DAYS if d <= TODAY]
    i = 0
    while i < len(seq):
        if seq[i][1] == 0:
            i += 1
            continue
        l = lane_of(seq[i][1])
        j = i
        while j + 1 < len(seq) and seq[j + 1][1] and lane_of(seq[j + 1][1]) == l:
            j += 1
        xs, xe = x0 + i * xw / YEARLEN, x0 + (j + 1) * xw / YEARLEN
        y = ry + (lanes - 1 - l) * lane + 2
        cls = ' class="hot"' if l == 6 else ""
        b.append(R(round(xs), y, max(1, round(xe - xs)), 6, cols[l], cls) + R(round(xs), y, max(1, round(xe - xs)), 1, "#f8fff0"))
        i = j + 1
    for k, lb in enumerate(["1", "2", "4", "8", "16", "32", "64"]):
        b.append(text(lb, lx + lw - 3, ry + (lanes - 1 - k) * lane + 2, "#2c6a38", anchor="end"))
    tx = x0 + (dt.date.fromisoformat(TODAY) - _start).days * xw / YEARLEN
    b.append(f'<rect class="ph" x="{x0}" y="{ry - 2}" width="2" height="{lanes * lane + 3}" fill="#f8f8c8" opacity=".75"/>')
    css.append(f".ph{{animation:ph 24s steps(48) infinite}}@keyframes ph{{to{{transform:translateX({tx - x0:.0f}px)}}}}"
               ".hot{animation:ld 2s steps(1) infinite}@keyframes ld{50%{opacity:.35}}")
    b.append(text(f"HIGHER = MORE ~ {S['active_days']} NOTES PLAYED", lx + lw / 2, ly + lh - 9, "#4c8a50", anchor="middle"))
    # mixer
    mx_, my = 8, 118
    b.append(R(mx_, my, 150, 66, "#2a2a34") + R(mx_ + 1, my + 1, 148, 64, "#3a3a46"))
    b.append(text("MIXER", mx_ + 5, my + 4, "#a8a8c0") + text("FADER = REPOS", mx_ + 145, my + 4, "#7a7a90", anchor="end"))
    short = {"PYTHON": "PY", "TYPESCRIPT": "TS", "C": "C", "JAVASCRIPT": "JS", "RUST": "RS", "C#": "C#"}
    rng = random.Random(6)
    for i, (k, v) in enumerate(S["langs"]):
        cx = mx_ + 8 + i * 24
        b.append(R(cx, my + 13, 6, 38, "#101014"))
        for s in range(9):
            b.append(R(cx + 1, my + 46 - s * 4, 4, 3, "#1c1c24"))
        segs = "".join(R(cx + 1, my + 46 - s * 4, 4, 3, "#58e078" if s < 5 else "#f8d038" if s < 7 else "#f85050") for s in range(9))
        kf = "".join(f"{p}%{{transform:scaleY({rng.uniform(.15, max(.3, v / LMAX)):.2f})}}" for p in range(0, 101, 20))
        b.append(f'<g class="vu{i}">{segs}</g>')
        css.append(f".vu{i}{{transform-origin:0 {my + 50}px;animation:vu{i} 5s steps(1) infinite}}@keyframes vu{i}{{{kf}}}")
        fx = cx + 10
        b.append(R(fx + 2, my + 13, 2, 38, "#101014"))
        ky = my + 47 - round(v / LMAX * 34)
        b.append(R(fx, ky, 6, 4, "#e8e8f0") + R(fx, ky + 2, 6, 1, lcol(k)))
        b.append(text(lshort(k)[:2], cx + 7, my + 55, "#e8e8f0", anchor="middle"))
        b.append(text(str(v), fx + 9, ky, "#a8a8c0") if False else "")
    # LCD readouts
    rd = [("PLAYS", str(S["contrib_year"])), ("ALL TIME", str(S["contrib_all"])), ("PEAK BPM", str(S["best_day"])),
          ("LOOP", f"{S['streak']}D"), ("ISSUES", str(S["issues"])), ("PRS", str(S["prs"]))]
    for i, (k, v) in enumerate(rd):
        x, y = 164 + (i % 2) * 55, my + (i // 2) * 22
        b.append(lcd(x, y, 52, 20) + text(k, x + 3, y + 3, "#3c8a48") + text(v, x + 48, y + 11, "#98f088", anchor="end"))
    return doc(W, H, "".join(b), "".join(css), f"Piano roll of every day of {S['year']} with a language mixer and stat readouts")


def st_eq():
    H = 136
    b, css = [metal(H, edge=False)], []
    rng = random.Random(9)
    # graphic EQ by weekday
    px, py, pw, ph = 8, 4, 162, 72
    b.append(R(px, py, pw, ph, "#2a2a34") + R(px + 1, py + 1, pw - 2, ph - 2, "#3a3a46"))
    b.append(text("GRAPHIC EQ ~ BY WEEKDAY", px + 5, py + 4, "#a8a8c0"))
    mxw = max(1, max(WD))
    pts = []
    for i, v in enumerate(WD):
        cx = px + 15 + i * 22
        top, bot = py + 22, py + 56
        b.append(R(cx - 1, top, 3, bot - top, "#101014"))
        for t in range(top, bot + 1, 6):
            b.append(R(cx - 5, t, 2, 1, "#5a5a6a") + R(cx + 4, t, 2, 1, "#5a5a6a"))
        ky = bot - round(v / mxw * (bot - top))
        pts.append((cx, ky))
        hi = v == mxw
        b.append(R(cx - 4, ky - 2, 9, 5, "#f8d038" if hi else "#e8e8f0") + R(cx - 4, ky, 9, 1, "#a07818" if hi else "#9a9aa4"))
        b.append(text(str(v), cx + 1, top - 9, "#f8d038" if hi else "#c8c8d8", anchor="middle"))
        b.append(text("SMTWTFS"[i], cx + 1, bot + 5, "#e8e8f0", anchor="middle"))
    b.append('<polyline points="' + " ".join(f"{x + .5},{y + .5}" for x, y in pts) + '" fill="none" stroke="#58e078" stroke-width="1" opacity=".55" shape-rendering="auto"/>')
    # rhythm readouts
    wk = WD[0] + WD[6]
    for i, (k, v) in enumerate([("AVG / DAY", f"{S['contrib_year'] / max(1, S['active_days']):.1f}"), ("TOP DAY", f"{DOW[WD.index(max(WD))]} {max(WD)}"),
                                ("WEEKENDS", f"{round(wk / max(1, sum(WD)) * 100)}%"), ("DAYS ON", f"{S['active_days']}/{ELAPSED}")]):
        y = py + i * 18
        b.append(lcd(176, y, 96, 16) + text(k, 180, y + 5, "#3c8a48") + text(v, 268, y + 5, "#98f088", anchor="end"))
    # spectrum analyzer: 53 weeks
    sx, sy, sw, sh = 8, 80, 264, 52
    b.append(lcd(sx, sy, sw, sh))
    b.append(text(f"SPECTRUM ~ {len(WEEKS)} WEEKS", sx + 4, sy + 3, "#3c8a48") + text(f"PEAK WEEK {max(WEEKS)}", sx + sw - 4, sy + 3, "#3c8a48", anchor="end"))
    base, maxh = sy + sh - 12, 28
    mxk = max(1, max(WEEKS))
    step = 259 / len(WEEKS)
    for i, v in enumerate(WEEKS):
        x = sx + 4 + i * step
        hgt = 0 if v == 0 else max(2, round(math.sqrt(v / mxk) * maxh))
        segs = []
        for s in range(0, hgt, 2):
            col = "#58e078" if s < 18 else "#f8d038" if s < 26 else "#f85050"
            segs.append(R(round(x), base - s - 1, 3, 1, col))
        b.append(R(round(x), base - 1, 3, 1, "#1c3a22"))
        if segs:
            b.append("".join(segs))
            b.append(R(round(x), base - hgt - 2, 3, 1, "#f8f8c8"))
    for m in range(12):
        x = sx + 4 + ((dt.date(S["year"], m + 1, 1) - _start).days + 4) / 7 * step
        if m % 2 == 0:
            b.append(text(MON3[m], round(x), base + 2, "#2c6a38"))
    return doc(W, H, "".join(b), "".join(css), "Graphic EQ of contributions by weekday and a 53-week spectrum analyzer")


def st_tracks_head():
    H = 24
    b = [metal(H, edge=False)]
    b.append(R(8, 4, W - 16, 16, "#1c1c24") + text("TRACK SELECT", 14, 9, "#f8d038"))
    b.append(text(f"6 PUBLIC ~ {S['repos']} TOTAL", W - 14, 9, "#a8a8c0", anchor="end"))
    return doc(W, H, "".join(b), "", "Track select: public projects")


def st_track(i):
    repo, name, short, line = PROJ[i]
    H = 44
    parts, tot = mix(repo)
    rng = random.Random(repo)
    b, css = [metal(H, edge=False)], []
    b.append(R(8, 2, W - 16, H - 4, "#1c1c24") + R(9, 3, W - 18, H - 6, "#26262e"))
    b.append(lcd(13, 7, 22, 15) + text(f"{i + 1:02d}", 24, 11, "#98f088", anchor="middle"))
    b.append(R(13, 25, 22, 13, "#3a3a46") + R(13, 25, 22, 1, "#5a5a68"))
    b.append(poly([(21, 28), (21, 35), (27, 31.5)], "#58e078", 'class="pl"' if i == 0 else ""))
    b.append(text(name, 42, 7, "#ffffff") + text(size_s(tot), W - 14, 7, "#f8d038", anchor="end"))
    b.append(text(line, 42, 16, "#a8a8c0"))
    # language mix legend
    x = 42
    for k, f in parts:
        lab = f"{LSHORT.get(k, k)} {max(1, round(f * 100))}%"
        if x + tw(lab) > W - 14:
            break
        b.append(R(x, 26, 4, 5, lcol(k)) + text(lab, x + 6, 25, "#c8c8d8"))
        x += tw(lab) + 12
    # waveform coloured by language share
    wx, ww, wy = 42, W - 56, 37
    n = ww // 2
    cum, edges = 0, []
    for k, f in parts:
        cum += f
        edges.append((cum, lcol(k)))
    ph1, ph2 = rng.random() * 6, rng.random() * 6
    bars = []
    for t in range(n):
        u = t / n
        col = next(c for e, c in edges if u <= e + 1e-9)
        a = abs(math.sin(u * 23 + ph1) * .6 + math.sin(u * 61 + ph2) * .4) * (.5 + .5 * rng.random())
        hgt = max(1, round(a * 4))
        bars.append(R(wx + t * 2, wy - hgt, 1, hgt * 2, col))
    b.append(f'<g opacity=".9">{"".join(bars)}</g>')
    if i == 0:
        css.append(".pl{animation:bl 2s steps(1) infinite}@keyframes bl{50%{opacity:.3}}")
    return doc(W, H, "".join(b), "".join(css), f"Track {i + 1}: {name.title()}, {line.lower()}")


def st_tape():
    H = 104
    b, css = [metal(H, edge=False)], []
    # deck well
    b.append(R(8, 2, W - 16, 78, "#101014") + R(10, 4, W - 20, 74, "#1c1c24"))
    cx0, cy0, cw, ch = 14, 8, 252, 68
    b.append(R(cx0, cy0, cw, ch, "#2a2a34") + R(cx0 + 2, cy0 + 2, cw - 4, ch - 4, "#3a3a46"))
    for x, y in [(cx0 + 5, cy0 + 5), (cx0 + cw - 6, cy0 + 5), (cx0 + 5, cy0 + ch - 6), (cx0 + cw - 6, cy0 + ch - 6)]:
        b.append(R(x - 1, y - 1, 3, 3, "#5a5a68") + R(x, y, 1, 1, "#1c1c24"))
    lx, ly, lw, lh = cx0 + 10, cy0 + 4, cw - 20, 48
    b.append(R(lx, ly, lw, lh, "#ece2c4") + R(lx, ly, lw, 9, "#e86848") + R(lx, ly + 9, lw, 2, "#f8b030") + R(lx, ly + 11, lw, 1, "#58a8d8"))
    b.append(text("NOW TARGETING", lx + 4, ly + 1, "#ffffff") + text(f"VOL. {S['year']}", lx + lw - 4, ly + 1, "#ffffff", anchor="end"))
    wx, wy, ww, wh = lx + lw // 2 - 24, ly + 16, 48, 24
    b.append(R(wx, wy, ww, wh, "#2a2a34") + R(wx + 1, wy + 1, ww - 2, wh - 2, "#4a3828"))
    side_a, side_b = FOCUS_SHORT[:4], FOCUS_SHORT[4:]
    b.append(text("A", lx + 4, ly + 15, "#e86848"))
    for k, f in enumerate(side_a):
        b.append(text(f, lx + 11, ly + 15 + k * 8, "#3a3048"))
    b.append(text("B", lx + lw - 4, ly + 15, "#e86848", anchor="end"))
    for k, f in enumerate(side_b):
        b.append(text(f, lx + lw - 11, ly + 15 + k * 8, "#3a3048", anchor="end"))
    # reels with tape pack that moves from left to right
    for k, rx in enumerate((wx + 12, wx + ww - 12)):
        ry = wy + wh // 2
        b.append(f'<circle cx="{rx}" cy="{ry}" r="{9 if k == 0 else 6}" fill="#5a3a20" shape-rendering="auto">'
                 f'</circle>')
        hub = disc(0, 0, 4, "#e8e8f0") + R(-1, -4, 2, 8, "#3a3a46") + R(-4, -1, 8, 2, "#3a3a46") + disc(0, 0, 1, "#3a3a46")
        b.append(f'<g transform="translate({rx} {ry})"><g class="reel">{hub}</g></g>')
    css.append(".reel{animation:rl 8s steps(8) infinite}@keyframes rl{to{transform:rotate(360deg)}}")
    # tape path at the bottom of the shell
    b.append(poly([(cx0 + 50, cy0 + ch - 2), (cx0 + 62, cy0 + ch - 12), (cx0 + cw - 62, cy0 + ch - 12), (cx0 + cw - 50, cy0 + ch - 2)], "#2a2a34"))
    for hx in (cx0 + 80, cx0 + cw // 2, cx0 + cw - 80):
        b.append(R(hx - 3, cy0 + ch - 10, 6, 6, "#1c1c24") + R(hx - 2, cy0 + ch - 9, 4, 4, "#5a5a68"))
    b.append(R(cx0 + 62, cy0 + ch - 7, cw - 124, 1, "#5a3a20"))
    # transport buttons
    by = 84
    btns = [("REW", None), ("PLAY", "#58e078"), ("FF", None), ("STOP", None), ("REC", "#f83030")]
    for k, (lab, led) in enumerate(btns):
        x = 10 + k * 34
        down = lab == "PLAY"
        b.append(R(x, by + (2 if down else 0), 31, 16 - (2 if down else 0), "#2a2a34") + R(x + 1, by + 1 + (2 if down else 0), 29, 13 - (2 if down else 0), "#e8e8f0" if not down else "#c8c8d0"))
        b.append(text(lab, x + 16, by + 5 + (1 if down else 0), "#3a3a48", anchor="middle"))
        if led:
            b.append(R(x + 26, by + 3 + (2 if down else 0), 2, 2, led, 'class="led"' if down else 'opacity=".35"'))
    css.append(".led{animation:ld 2s steps(1) infinite}@keyframes ld{50%{opacity:.3}}")
    b.append(lcd(184, by, 86, 16) + text("COUNTER", 188, by + 5, "#3c8a48") + text(f"{S['contrib_all']:04d}", 266, by + 5, "#98f088", anchor="end"))
    return doc(W, H, "".join(b), "".join(css), "Cassette deck: what I'm targeting, side A and side B")


def st_footer():
    H = 40
    b, css = [metal(H)], []
    for gx in (10, W - 70):
        b.append(R(gx, 7, 60, 26, "#2a2a34"))
        for y in range(9, 32, 3):
            for x in range(gx + 2 + (y // 3 % 2), gx + 59, 3):
                b.append(R(x, y, 1, 1, "#0e0e12"))
    b.append(text("THANKS FOR LISTENING", W / 2, 10, "#3a3a48", anchor="middle"))
    b.append(f'<g class="ps">{text("PRESS START ~ " + str(S["year"] + 1), W / 2, 22, "#e03838", anchor="middle")}</g>')
    css.append(".ps{animation:ld 2s steps(1) infinite}@keyframes ld{50%{opacity:0}}")
    return doc(W, H, "".join(b), "".join(css), "Thanks for listening")


def soundtest():
    files = {"deck": st_deck(), "console": st_console(), "eq": st_eq(), "tracks": st_tracks_head()}
    for i in range(len(PROJ)):
        files[f"track-{i + 1}"] = st_track(i)
    files["tape"] = st_tape()
    files["footer"] = st_footer()
    tracks = "\n".join(f'<a href="https://github.com/{USER}/{p[0]}"><img src="./assets/track-{i + 1}.svg" alt="Track {i + 1}: {p[1].title()}, {p[3].lower()}" width="100%"/></a>'
                       for i, p in enumerate(PROJ))
    md = f"""<div align="center">

<img src="./assets/deck.svg" alt="{S['name'].title()} sound test, volume {S['year']}" width="100%"/>
<img src="./assets/console.svg" alt="Piano roll: every day of {S['year']} is a note, higher means more contributions. {S['contrib_year']} contributions, best day {S['best_day']}, {S['streak']}-day streak." width="100%"/>
<img src="./assets/eq.svg" alt="Contributions by weekday and by week" width="100%"/>
<img src="./assets/tracks.svg" alt="Track select" width="100%"/>
{tracks}
<img src="./assets/tape.svg" alt="Now targeting: {', '.join(f.lower() for f in S['focus'])}" width="100%"/>
<img src="./assets/footer.svg" alt="Thanks for listening" width="100%"/>

</div>
"""
    return files, md




if __name__ == "__main__":
    files, md = soundtest()
    d = os.path.join(ROOT, "assets")
    os.makedirs(d, exist_ok=True)
    for f in os.listdir(d):
        if f.endswith(".svg") and f[:-4] not in files:
            os.remove(os.path.join(d, f))
    for k, v in files.items():
        with open(os.path.join(d, k + ".svg"), "w") as fh:
            fh.write(v)
    with open(os.path.join(ROOT, "README.md"), "w") as fh:
        fh.write(md)
    print(f"built {len(files)} panels, {sum(map(len, files.values())) // 1024} KB")
