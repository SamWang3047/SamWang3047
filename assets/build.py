"""Generates the animated SVGs used by the profile README.

Run:  python assets/build.py
Needs fontTools and the Bahnschrift font that ships with Windows. All lettering is
converted to outlines, so the SVGs render the same everywhere with no web fonts.
"""
import random
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

OUT = Path(__file__).parent
FONT = "C:/Windows/Fonts/bahnschrift.ttf"
W = 831  # width of the README column on a GitHub profile page


# ---------------------------------------------------------------- lettering
class Face:
    def __init__(self, wght, wdth):
        self.font = instancer.instantiateVariableFont(TTFont(FONT), {"wght": wght, "wdth": wdth})
        self.glyphs = self.font.getGlyphSet()
        self.cmap = self.font.getBestCmap()
        self.upem = self.font["head"].unitsPerEm

    def width(self, s, size, track=0):
        return sum(self.glyphs[self.cmap[ord(c)]].width for c in s) * size / self.upem + track * len(s)

    def d(self, s, x, y, size, anchor="start", track=0):
        k = size / self.upem
        w = self.width(s, size, track)
        x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
        out = []
        for c in s:
            g = self.glyphs[self.cmap[ord(c)]]
            pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
            g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
            out.append(pen.getCommands())
            x += g.width * k + track
        return "".join(out)

    def text(self, s, x, y, size, fill, **kw):
        return f'<path fill="{fill}" d="{self.d(s, x, y, size, **kw)}"/>'


BOLD, SEMI, REG, COND = Face(700, 100), Face(600, 100), Face(400, 100), Face(600, 80)

MOTION_OFF = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def svg(w, h, title, css, body, defs=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
        f"<title>{title}</title><style>{css}{MOTION_OFF}</style><defs>{defs}</defs>{body}</svg>"
    )


def rect(x, y, w, h, fill, r=0, extra=""):
    rr = f' rx="{r}"' if r else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}"{rr} fill="{fill}"{extra}/>'


# ---------------------------------------------------------------- hero
HERO = {
    "dark": dict(
        sky=["#081423", "#12304a", "#486273", "#e39a5f"], ink="#f6ecd6", soft="#c3d3dc",
        far="#1d3a50", mid="#142b3f", near="#0c1c2b", win="#ffd684", win_o=.85, gold="#e8b04a",
        stone="#26323e", stone2="#34424f", water="#10283a", glint="#f0b06c", glint2="#6fa0b8",
        station="#a8703a", station2="#6e4526", stationwin="#ffdc8f", copper="#4f8f7b",
        spire="#9fc4e8", wire="#7f94a3", pole="#3c4c5a", glass="#ffe2a0", wheel="#5a6873", bogie="#46535e",
    ),
    "light": dict(
        sky=["#8fc3df", "#c3dfe8", "#f1ecd9", "#ffd9a0"], ink="#0f2a3d", soft="#2c4a5d",
        far="#b3ccd6", mid="#8fb0c0", near="#668a9d", win="#f7fbfc", win_o=.6, gold="#d99a27",
        stone="#7a7f84", stone2="#96999b", water="#6fa3b5", glint="#fff1d4", glint2="#cfe6ec",
        station="#d9a04e", station2="#a86f30", stationwin="#5d4a35", copper="#4c9a82",
        spire="#4f7f98", wire="#51687a", pole="#46596a", glass="#d8edf3", wheel="#1a1f24", bogie="#23292f",
    ),
}
DECK = 268


def windows(rng, x, y, w, h, step=(6, 8), size=(2.4, 3.4), density=.42):
    """Lit windows of one tower, split into a steady set and two that flicker."""
    sets = ["", "", ""]
    yy = y + 6
    while yy < y + h - 4:
        xx = x + 4
        while xx < x + w - 4:
            if rng.random() < density:
                sets[rng.choices([0, 1, 2], [8, 1, 1])[0]] += f"M{xx:.1f} {yy:.1f}h{size[0]}v{size[1]}h-{size[0]}z"
            xx += step[0]
        yy += step[1]
    return sets


def tram(c):
    """W-class tram, facing right. Origin: rail level at the rear end."""
    green, dark, cream, gold = "#1f6345", "#143f2d", "#f3e6c4", "#e6b13c"
    L = 176
    s = [f'<path d="M74-62L38-80" stroke="{c["wire"]}" stroke-width="1.6"/>']
    for x in (30, 46, 130, 146):
        s.append(f'<circle cx="{x}" cy="-5" r="5" fill="{c["wheel"]}"/><circle cx="{x}" cy="-5" r="1.8" fill="#b9c2c9"/>')
    s.append(rect(20, -12, 36, 5, c["bogie"], 1) + rect(120, -12, 36, 5, c["bogie"], 1))
    s.append(f'<path d="M4-12V-46Q4-56 14-56H{L-14}Q{L-4}-56 {L-4}-46V-12Z" fill="{cream}"/>')
    s.append(f'<path d="M4-12V-29H{L-4}V-12Z" fill="{green}"/>')
    s.append(rect(4, -31, L - 8, 2.2, gold))
    s.append(f'<path d="M10-56Q14-63 26-63H{L-26}Q{L-14}-63 {L-10}-56Z" fill="{dark}"/>')
    for i in range(10):
        x = 11 + i * 15.6
        if i in (4, 5):
            s.append(rect(x - 1, -50, 14.4, 38, dark, 1.5) + rect(x + 1.2, -48, 10, 18, c["glass"], 1))
        else:
            s.append(rect(x, -50, 12.4, 16, c["glass"], 1.5))
    # passengers
    for x in (18, 49, 113, 144):
        s.append(f'<circle cx="{x}" cy="-41" r="3" fill="{dark}" opacity=".75"/>'
                 f'<path d="M{x-4.5}-34q0-4.500 4.500-4.500t4.500 4.500z" fill="{dark}" opacity=".75"/>')
    s.append(rect(L - 46, -73, 34, 12, "#11161a", 2))
    s.append(BOLD.text("3047", L - 29, -63.4, 10, "#ffd25e", anchor="middle", track=.6))
    s.append(f'<circle cx="{L-6}" cy="-21" r="3" fill="#fff4cf"/>')
    s.append(BOLD.text("SAM", 32, -17, 9, gold, anchor="middle", track=1))
    s.append(BOLD.text("WANG", 136, -17, 9, gold, anchor="middle", track=1))
    return "".join(s)


def hero(theme):
    c = HERO[theme]
    rng = random.Random(3047)
    H = 340
    sky = "".join(f'<stop offset="{o}" stop-color="{k}"/>' for o, k in zip((0, .42, .74, 1), c["sky"]))
    defs = (
        f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="{DECK}" gradientUnits="userSpaceOnUse">{sky}</linearGradient>'
        f'<clipPath id="frame"><rect width="{W}" height="{H}" rx="10"/></clipPath>'
    )
    b = [rect(0, 0, W, H, "url(#sky)")]

    if theme == "dark":
        for i in range(46):
            x, y = rng.uniform(8, W - 8), rng.uniform(6, 120)
            if x < 350 and 28 < y < 140:  # keep the lettering clear
                continue
            b.append(f'<circle class="t{i % 3}" cx="{x:.0f}" cy="{y:.0f}" r="{rng.choice([.7, .9, 1.3])}" fill="#fff" opacity=".75"/>')
    else:
        for y, s, k in ((40, 1, "c0"), (84, .7, "c1")):
            b.append(f'<g class="{k}"><path transform="translate({430 if k == "c0" else 330} {y}) scale({s})" '
                     f'd="M0 20q2-12 16-11q6-13 22-8q14-6 20 6q16-1 17 13z" fill="#fff" opacity=".8"/></g>')

    lit = ["", "", ""]

    def tower(x, y, w, fill, top="", density=.42, step=(6, 8)):
        b.append(f'<path d="M{x} {DECK}V{y}{top or f"H{x+w}"}V{DECK}Z" fill="{fill}"/>')
        for i, p in enumerate(windows(rng, x, y + 4, w, DECK - y - 4, step, density=density)):
            lit[i] += p

    # far layer
    for x, y, w in ((0, 214, 40), (44, 196, 30), (150, 206, 40), (232, 190, 28), (300, 176, 30), (342, 160, 26),
                    (398, 150, 34), (452, 128, 26), (596, 112, 30), (668, 126, 28), (742, 118, 30), (800, 140, 31)):
        b.append(rect(x, y, w, DECK - y, c["far"]))

    # mid layer, with recognisable CBD towers
    tower(424, 172, 32, c["mid"])
    tower(470, 104, 30, c["mid"], "l6-8h18l6 8")                       # 101 Collins
    b.append(f'<path d="M485 96V66" stroke="{c["mid"]}" stroke-width="2.4"/>')
    tower(508, 92, 34, c["mid"], "h5v-12h6v-10h12v10h6v12h5")          # 120 Collins
    b.append(f'<path d="M525 70V34" stroke="{c["mid"]}" stroke-width="2.4"/>')
    tower(552, 118, 24, c["mid"], "l12-8l12 8")                         # Rialto
    tower(576, 100, 28, c["mid"], "l14-9l14 9")
    tower(622, 48, 34, c["near"], "q17-14 34 0", .5)                    # Australia 108
    b.append(f'<path d="M617 100l8-9h28l8 9l-8 9h-28z" fill="{c["gold"]}"/>')
    tower(684, 38, 46, c["near"], "l10-14h26l10 14", .5)                # Eureka Tower
    b.append(f'<path d="M684 66V38l10-14h26l10 14V66Z" fill="{c["gold"]}"/>'
             f'<path d="M716 24h4v96h-4z" fill="#c9412f"/>')
    tower(740, 150, 28, c["mid"])
    tower(806, 176, 25, c["mid"])

    # St Paul's Cathedral
    b.append(f'<path d="M414 {DECK}V206l9-58l9 58v14h26v-34l6-32l6 32v34h18v-34l6-32l6 32V{DECK}Z" fill="{c["near"]}"/>')

    # Arts Centre spire
    sx = 782
    b.append(f'<g fill="none" stroke="{c["spire"]}" stroke-width="1.100" opacity=".95">')
    b.append(f'<path d="M{sx} 74V130M{sx-28} {DECK}Q{sx-6} 190 {sx} 116Q{sx+6} 190 {sx+28} {DECK}"/>')
    prev = None
    for i in range(9):
        t = i / 8
        y = 134 + (DECK - 134) * t
        hw = 2 + 26 * t ** 1.9
        b.append(f'<path d="M{sx-hw:.1f} {y:.1f}H{sx+hw:.1f}"/>')
        if prev:
            b.append(f'<path d="M{sx-prev[0]:.1f} {prev[1]:.1f}L{sx+hw:.1f} {y:.1f}M{sx+prev[0]:.1f} {prev[1]:.1f}L{sx-hw:.1f} {y:.1f}"/>')
        prev = (hw, y)
    b.append("</g>")

    for i, p in enumerate(lit):
        b.append(f'<path class="w{i}" d="{p}" fill="{c["win"]}" opacity="{c["win_o"]}"/>')

    # Flinders Street Station
    st, st2, sw = c["station"], c["station2"], c["stationwin"]
    b.append(rect(28, 222, 330, DECK - 222, st) + rect(24, 218, 338, 5, st2) + rect(28, 243, 330, 2.500, st2))
    for i in range(20):
        x = 48 + i * 13.6
        b.append(f'<path d="M{x:.1f} 240v-9a3.500 3.500 0 0 1 7 0v9z" fill="{sw}"/>' + rect(x, 249, 7, 12, sw))
    b.append(rect(34, 190, 24, 32, st) + rect(31, 187, 30, 4, st2) + f'<path d="M34 187q12-20 24 0z" fill="{c["copper"]}"/>'
             f'<path d="M46 178v-12" stroke="{c["copper"]}" stroke-width="2"/>'
             f'<circle cx="46" cy="203" r="7" fill="#fff8e4" stroke="{st2}" stroke-width="1.500"/>'
             f'<path class="hand" d="M46 203V198" stroke="#222" stroke-width="1.200"/><path d="M46 203h3.500" stroke="#222" stroke-width="1.200"/>')
    b.append(rect(318, 196, 72, DECK - 196, st) + rect(314, 192, 80, 5, st2) + rect(332, 178, 44, 15, st) + rect(329, 175, 50, 4, st2))
    b.append(f'<path d="M333 175Q334 150 354 146Q374 150 375 175Z" fill="{c["copper"]}"/>' + rect(350, 137, 8, 10, c["copper"])
             + f'<path d="M354 138v-13" stroke="{c["copper"]}" stroke-width="2"/>')
    for x in (338, 347, 356, 365):
        b.append(rect(x, 181, 5, 9, sw))
    b.append(f'<path d="M328 {DECK}V236a26 26 0 0 1 52 0V{DECK}Z" fill="{st2}"/>'
             f'<path d="M333 {DECK}V236a21 21 0 0 1 42 0V{DECK}Z" fill="{sw}"/>'
             f'<path d="M354 215V{DECK}M340 220V{DECK}M368 220V{DECK}M333 238H375" stroke="{st2}" stroke-width="1.600"/>')

    # Princes Bridge and the Yarra
    b.append(rect(0, DECK, W, H - DECK, c["water"]))
    for i in range(34):
        x, y, w = rng.uniform(0, W), rng.uniform(292, H - 4), rng.uniform(14, 52)
        b.append(rect(round(x), round(y), round(w), 1.6, c["glint"] if i % 3 else c["glint2"], .8, f' class="g{i % 4}"'))
    arches = "".join(f"M{x} {H}V318Q{x+118} 258 {x+236} 318V{H}Z" for x in (28, 298, 568))
    b.append(f'<path fill-rule="evenodd" d="M0 {DECK}H{W}V{H}H0Z{arches}" fill="{c["stone"]}"/>')
    b.append("".join(f'<path d="M{x} 318Q{x+118} 258 {x+236} 318" fill="none" stroke="{c["stone2"]}" stroke-width="4"/>' for x in (28, 298, 568)))
    b.append(rect(0, DECK, W, 5, c["stone2"]))

    # overhead wire, poles, tram
    b.append(f'<path d="M0 {DECK-80}H{W}" stroke="{c["wire"]}" stroke-width="1.100"/>')
    for x in (236, 516, 796):
        b.append(f'<path d="M{x} {DECK}V{DECK-92}M{x} {DECK-86}h-26" stroke="{c["pole"]}" stroke-width="3" fill="none"/>')
    b.append(f'<g class="tram"><g transform="translate(0 {DECK})">{tram(c)}</g></g>')

    b.append(BOLD.text("Hi, I’m Sam", 34, 76, 56, c["ink"]))
    b.append(REG.text("Building practical software across", 37, 106, 18, c["soft"]))
    b.append(REG.text("AI, backend and infrastructure", 37, 129, 18, c["soft"]))

    css = (
        ".tram{transform:translateX(470px);animation:run 18s linear infinite}"
        "@keyframes run{0%{transform:translateX(-200px);animation-timing-function:cubic-bezier(.2,.6,.3,1)}"
        "34%,54%{transform:translateX(470px);animation-timing-function:cubic-bezier(.7,0,.8,.4)}"
        "80%,100%{transform:translateX(860px)}}"
        "@keyframes tw{50%{opacity:.15}}@keyframes gl{50%{transform:translateX(12px);opacity:.2}}"
        ".t0{animation:tw 4s infinite}.t1{animation:tw 5.500s 1s infinite}.t2{animation:tw 7s 2s infinite}"
        ".w1{animation:tw 9s 1s infinite}.w2{animation:tw 13s 4s infinite}"
        ".g0{animation:gl 5s infinite}.g1{animation:gl 6s 1s infinite}.g2{animation:gl 7s .5s infinite}.g3{animation:gl 4.500s 2s infinite}"
        "@keyframes dr{to{transform:translateX(60px)}}.c0{animation:dr 40s ease-in-out infinite alternate}.c1{animation:dr 55s ease-in-out infinite alternate-reverse}"
        ".hand{transform-origin:46px 203px;animation:sp 60s linear infinite}@keyframes sp{to{transform:rotate(360deg)}}"
    )
    return svg(W, H, "A tram crossing Princes Bridge in front of the Melbourne skyline",
               css, f'<g clip-path="url(#frame)">{"".join(b)}</g>', defs)


# ---------------------------------------------------------------- split-flap stack board
BOARD = [
    ("AGENTS", "CLAUDE CODE·OPENCODE·MCP", "#c7a6ea"),
    ("AI", "PYTHON·PYTORCH·TENSORFLOW", "#f0b23c"),
    ("BACKEND", "JAVA·SPRING BOOT·GO·NODE.JS·POSTGRES", "#4cc2ab"),
    ("WEB", "TYPESCRIPT·REACT·NEXT.JS", "#f07a62"),
    ("INFRA", "LINUX·NGINX·DOCKER·AWS·CLOUDFLARE", "#7fb4e6"),
]


def board(theme):
    rng = random.Random(8)
    cw, ch, rowh = 17, 26, 34
    left, top = 24, 22
    H = top * 2 + rowh * len(BOARD) - (rowh - ch)
    defs, used, rows = [], set(), []
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    for r, (line, stack, colour) in enumerate(BOARD):
        y = top + r * rowh
        defs.append(f'<clipPath id="r{r}"><rect x="0" y="{y}" width="{W}" height="{ch}"/></clipPath>')
        cells, glyphs = "", ""
        for col, ch_ in enumerate(line.ljust(7) + stack.ljust(37)):
            x = left + col * cw + (30 if col >= 7 else 0)
            if col < 7 or col - 7 < 37:
                cells += f"M{x+.75:g} {y}h{cw-1.5}v{ch}h-{cw-1.5}z"
            if ch_ == " ":
                continue
            fill = colour if col < 7 or ch_ == "·" else "#f4eedd"
            seq = [ch_] + rng.choices(alphabet, k=5)
            used.update(seq)
            strip = "".join(f'<use href="#g{ord(g)}" y="{i * ch}"/>' for i, g in enumerate(seq))
            delay = 1.2 + col * .045 + r * .22
            glyphs += (f'<g transform="translate({x + cw / 2:g} {y})" fill="{fill}">'
                       f'<g class="f" style="animation-delay:{delay:.2f}s">{strip}</g></g>')
        rows.append(f'<path d="{cells}" fill="#1d232a"/><g clip-path="url(#r{r})">{glyphs}</g>'
                    f'<path d="M{left} {y + ch / 2}H{W - left}" stroke="#0a0d11" stroke-width=".8" opacity=".7"/>')
    for g in sorted(used):
        if g == "·":
            defs.append(f'<circle id="g{ord(g)}" cy="{ch / 2}" r="2.200"/>')
            continue
        defs.append(f'<path id="g{ord(g)}" d="{COND.d(g, 0, 19.5, 18.5, anchor="middle")}"/>')
    frame = "#2f3943" if theme == "dark" else "#0a0d11"
    body = rect(.5, .5, W - 1, H - 1, "#0a0d11", 10, f' stroke="{frame}"') + "".join(rows)
    css = (f".f{{animation:flap 16s steps(5) infinite}}"
           f"@keyframes flap{{0%{{transform:translateY(-{5 * ch}px)}}4%,100%{{transform:none}}}}")
    return svg(W, H, "Stack", css, body, "".join(defs))


# ---------------------------------------------------------------- panel colours
CARD = {
    "dark": dict(bg="#11171e", border="#2f3943", ink="#f2ede0", soft="#aab6c0", paper="#e9e3d2", line="#8d98a3",
                 ai=("#f0b23c", "#2a2312", "#5d4a1c"), web=("#f07a62", "#2c1a1a", "#66342c"), backend=("#4cc2ab", "#10262a", "#21545a"), infra=("#7fb4e6", "#13212f", "#2b4d6e")),
    "light": dict(bg="#ffffff", border="#d1d9e0", ink="#12222f", soft="#4a5a68", paper="#ffffff", line="#8b98a4",
                  ai=("#d8921a", "#fcf1d8", "#efd293"), web=("#dc5a41", "#fce7e1", "#f2b9ab"), backend=("#168a75", "#dff1ed", "#9dd3c8"),
                  infra=("#2f78b7", "#e1eef9", "#a5cbe9"),
                  label=dict(ai="#8f5c08", web="#b03d27", backend="#0f6b5a", infra="#1f5f96")),
}
# ---------------------------------------------------------------- LiteDesk feature
def litedesk(theme):
    """Three people share one Windows desktop over direct encrypted links."""
    c = CARD[theme]
    a, bg, mid = c["infra"]
    H = 344
    people = [("Sam", "#e5533d"), ("Mia", "#2f86d6"), ("Leo", "#2f9e62")]
    screen = "#f6f3ea" if theme == "dark" else "#ffffff"
    pane, bar, text = "#dfe7ec", "#c3d0d9", "#8a9aa6"
    b = [rect(.5, .5, W - 1, H - 1, bg, 9.5, f' stroke="{c["border"]}"')]
    b.append(BOLD.text("LiteDesk", 30, 50, 34, c["ink"]))
    b.append(REG.text("Remote control for Windows, from a browser tab", 31, 76, 17, c["soft"]))

    # signalling: only the handshake passes through here
    b.append(f'<path class="hs" d="M156 124H314M346 124H486" stroke="{c["line"]}" stroke-width="2" stroke-dasharray="2 7" stroke-linecap="round"/>')
    b.append(f'<path d="M319 133a8 8 0 0 1 1-16a11 11 0 0 1 20-1a8.500 8.500 0 0 1 2 17z" fill="{c["line"]}"/>')
    b.append(SEMI.text("handshake only", 330, 153, 14, c["soft"], anchor="middle"))

    def pointer(k, scale=1):
        return f'<path transform="scale({scale})" d="M0 0V16l4.300-3.700 2.800 6.100 2.900-1.300-2.800-6H13z" fill="{k}" stroke="#fff" stroke-width="1.300"/>'

    # host PC
    hx, hy, hw, hh = 486, 94, 308, 186
    b.append(f'<path d="M{hx + 126} {hy + hh}h56l8 26h-72z" fill="{mid}"/>' + rect(hx + 96, hy + hh + 24, 116, 7, mid, 3.5))
    b.append(rect(hx, hy, hw, hh, screen, 9, f' stroke="{a}" stroke-width="5"'))
    b.append(rect(hx + 20, hy + 20, 150, 112, "#1d2a35", 5) + rect(hx + 20, hy + 20, 150, 14, bar, 5) + rect(hx + 20, hy + 28, 150, 6, bar))
    for i, (x, w, k) in enumerate(((0, 42, "#f0b23c"), (12, 74, "#9fb3c1"), (12, 56, "#4cc2ab"), (24, 82, "#9fb3c1"), (24, 48, "#f07a62"), (12, 66, "#9fb3c1"), (0, 20, "#f0b23c"))):
        b.append(f'<rect class="ty" style="animation-delay:{i * .3:.1f}s" x="{hx + 30 + x}" y="{hy + 43 + i * 12}" width="{w}" height="5" rx="2.500" fill="{k}"/>')
    b.append(rect(hx + 186, hy + 34, 102, 88, pane, 5) + rect(hx + 186, hy + 34, 102, 13, bar, 5) + rect(hx + 186, hy + 41, 102, 6, bar))
    for i, h in enumerate((22, 36, 28, 48, 40)):
        b.append(rect(hx + 197 + i * 17, hy + 114 - h, 11, h, a, 2))
    b.append(rect(hx + 2.5, hy + hh - 24, hw - 5, 21.5, pane) + "".join(rect(hx + 118 + i * 19, hy + hh - 20, 12, 12, a if i == 1 else text, 3) for i in range(4)))

    # viewers, their lines and their cursors on the shared desktop
    tracks, trains = "", ""
    for i, (name, k) in enumerate(people):
        y = 98 + i * 78
        cy = y + 37
        ty = 205 + i * 9
        if i == 0:
            d = f"M152 {cy + 8}H196q8 0 13 7L238 {ty - 6}q4 6 13 6H{hx}"
        elif i == 1:
            d = f"M152 {ty}H{hx}"
        else:
            d = f"M152 {cy - 8}H196q8 0 13-7L238 {ty + 6}q4-6 13-6H{hx}"
        tracks += f'<path d="{d}" fill="none" stroke="{k}" stroke-width="7"/>'
        trains += (f'<path class="go" style="animation-delay:-{i * .9:.1f}s" pathLength="100" d="{d}" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round"/>'
                   f'<path class="go back" style="animation-delay:-{i * 1.3 + .5:.1f}s" pathLength="100" d="{d}" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round"/>')
        b.append(rect(32, y, 120, 68, screen, 6, f' stroke="{k}" stroke-width="3"') + f'<path d="M33 {y + 14}V{y + 6}q0-5 5-5H146q5 0 5 5V{y + 14}z" fill="{k}"/>')
        b.append("".join(f'<circle cx="{42 + n * 7}" cy="{y + 8}" r="2" fill="#fff"/>' for n in range(3)))
        b.append(rect(42, y + 23, 50, 34, "#1d2a35", 2.5) + rect(100, y + 28, 40, 28, pane, 2.5))
        b.append("".join(rect(47, y + 29 + n * 7, w, 3, "#9fb3c1", 1.5) for n, w in enumerate((18, 32, 24, 14))))
    b.append(tracks + trains)
    b.append(f'<circle cx="368" cy="214" r="25" fill="{bg}" stroke="{c["ink"]}" stroke-width="4"/>' + rect(357, 211, 22, 16, c["ink"], 3)
             + f'<path d="M361.500 211v-5a6.500 6.500 0 0 1 13 0v5" fill="none" stroke="{c["ink"]}" stroke-width="3.200"/>')
    b.append(SEMI.text("end-to-end encrypted", 368, 262, 14, c["soft"], anchor="middle"))
    spots = [(hx + 92, hy + 62), (hx + 226, hy + 66), (hx + 176, hy + 128)]
    for i, ((name, k), (x, y)) in enumerate(zip(people, spots)):
        w = SEMI.width(name, 12) + 12
        tag = rect(11, 17, round(w), 17, k, 4) + SEMI.text(name, 17, 29.8, 12, "#fff")
        b.append(f'<g transform="translate({x} {y})"><g class="c{i}">{pointer(k, 1.15)}{tag}</g></g>')
        # the same movement, scaled down, in that person's own browser
        vx, vy = 42 + (x - hx - 20) * .33, 98 + i * 78 + 23 + (y - hy - 20) * .28
        b.append(f'<g transform="translate({vx:.1f} {vy:.1f}) scale(.36)"><g class="c{i}">{pointer(k, 2)}</g></g>')

    css = (".go{stroke-dasharray:4 200;stroke-dashoffset:5;animation:go 3.200s linear infinite}@keyframes go{from{stroke-dashoffset:5}to{stroke-dashoffset:-101}}"
           ".back{stroke-dasharray:9 200;stroke-dashoffset:-101;animation:bk 2.600s linear infinite}@keyframes bk{from{stroke-dashoffset:-101}to{stroke-dashoffset:10}}"
           ".hs{animation:hs 1.500s linear infinite}@keyframes hs{to{stroke-dashoffset:-9}}"
           ".ty{transform-box:fill-box;transform-origin:left;animation:ty 12s ease-out infinite}@keyframes ty{0%{transform:scaleX(0)}8%,92%{transform:none;opacity:1}100%{opacity:0}}"
           ".c0{animation:c0 9s ease-in-out infinite}@keyframes c0{0%,100%{transform:none}25%{transform:translate(-44px,-14px)}50%{transform:translate(18px,16px)}75%{transform:translate(-20px,24px)}}"
           ".c1{animation:c1 11s ease-in-out infinite}@keyframes c1{0%,100%{transform:none}30%{transform:translate(26px,-18px)}55%{transform:translate(-26px,20px)}80%{transform:translate(14px,14px)}}"
           ".c2{animation:c2 10s ease-in-out infinite}@keyframes c2{0%,100%{transform:none}35%{transform:translate(-90px,-26px)}65%{transform:translate(26px,6px)}}")
    return svg(W, H, "LiteDesk", css, "".join(b))


# ---------------------------------------------------------------- AI-native workflow map
def workflow(theme):
    c = CARD[theme]
    H, mid_y = 272, 122
    col = {k: c[k][0] for k in ("ai", "backend", "web", "infra")}
    lab = c.get("label", col)
    trunk = "#7d8a96" if theme == "dark" else "#5c6b78"
    spec, plan, work, review, ship = 66, 206, 412, 618, 764
    ys = {"ai": 48, "backend": mid_y, "web": 196}

    def branch(y):
        if y == mid_y:
            return f"M{plan} {y}H{review}"
        k = 26 if y > mid_y else -26
        return (f"M{plan} {mid_y}h36q12 0 18 {k / 2}L{plan + 98} {y - k / 2}q6 {k / 2} 18 {k / 2}H{review - 116}"
                f"q12 0 18 {-k / 2}L{review - 54} {mid_y + k / 2}q6 {-k / 2} 18 {-k / 2}H{review}")

    loop = f"M{review} {mid_y}V226q0 18-18 18H{plan + 18}q-18 0-18-18V{mid_y}"
    b = [rect(.5, .5, W - 1, H - 1, c["bg"], 9.5, f' stroke="{c["border"]}"')]
    track = lambda d, k, w=9, x="": f'<path d="{d}" fill="none" stroke="{k}" stroke-width="{w}" stroke-linejoin="round"{x}/>'
    train = lambda d, cls: f'<path class="tr {cls}" pathLength="100" d="{d}" fill="none" stroke="{c["paper"] if theme == "dark" else "#fff"}" stroke-width="4" stroke-linecap="round"/>'
    b.append(track(loop, col["infra"], 9))
    b.append(track(f"M{spec} {mid_y}H{plan}M{review} {mid_y}H{ship}", trunk))
    b += [track(branch(y), col[k]) for k, y in ys.items()]
    b += [train(loop, "k4"), train(f"M{spec} {mid_y}H{plan}", "k1"), train(f"M{review} {mid_y}H{ship}", "k3")]
    b += [train(branch(y), f"k2 {k}") for k, y in ys.items()]

    def stop(x, y, name, note, ring, big=False, tone=None):
        b.append(f'<circle cx="{x}" cy="{y}" r="{13 if big else 9}" fill="{c["bg"]}" stroke="{ring}" stroke-width="{5 if big else 4}"/>')
        name_y, note_y = (y - 18, y + 28) if tone else (y - 43, y - 24)  # branch stops / trunk stops
        b.append(BOLD.text(name, x, name_y, 18, c["ink"], anchor="middle"))
        b.append(REG.text(note, x, note_y, 13.5, tone or c["soft"], anchor="middle"))

    stop(spec, mid_y, "Spec", "scope and checks", trunk)
    stop(plan, mid_y, "Plan", "strongest model", c["ink"], True)
    stop(work, ys["ai"], "Explore", "low-cost model, read-only", col["ai"], tone=lab["ai"])
    stop(work, ys["backend"], "Build", "mid-tier model", col["backend"], tone=lab["backend"])
    stop(work, ys["web"], "Interface", "UI-focused model", col["web"], tone=lab["web"])
    stop(review, mid_y, "Review", "diff vs spec", c["ink"], True)
    stop(ship, mid_y, "Ship", "my call", trunk)
    tw = SEMI.width("Lessons go back into the project rules", 13.5) + 24
    b.append(rect(work - tw / 2, 234, tw, 20, c["bg"]))
    b.append(SEMI.text("Lessons go back into the project rules", work, 249, 13.5, lab["infra"], anchor="middle"))

    css = (".tr{stroke-dasharray:7 200;stroke-dashoffset:8;animation:10s linear infinite}"
           ".k1{stroke-dasharray:18 200;stroke-dashoffset:19;animation-name:k1}@keyframes k1{0%{stroke-dashoffset:19}14%,100%{stroke-dashoffset:-101}}"
           ".k2{animation-name:k2}@keyframes k2{0%,14%{stroke-dashoffset:8}44%,100%{stroke-dashoffset:-101}}"
           ".ai{animation-name:k2a}@keyframes k2a{0%,14%{stroke-dashoffset:8}38%,100%{stroke-dashoffset:-101}}"
           ".web{animation-name:k2w}@keyframes k2w{0%,14%{stroke-dashoffset:8}50%,100%{stroke-dashoffset:-101}}"
           ".k3{stroke-dasharray:18 200;stroke-dashoffset:19;animation-name:k3}@keyframes k3{0%,54%{stroke-dashoffset:19}68%,100%{stroke-dashoffset:-101}}"
           ".k4{stroke-dasharray:5 200;animation-name:k4}@keyframes k4{0%,60%{stroke-dashoffset:8}98%,100%{stroke-dashoffset:-101}}")
    return svg(W, H, "AI-native workflow", css, "".join(b))


def card(theme, line, name, stack, art, desc):
    c = CARD[theme]
    a, bg, mid = c[line]
    picture, css = art(c, a, bg, mid)
    defs = f'<clipPath id="k"><path d="M1 {IH}V10a9 9 0 0 1 9-9H{CW-10}a9 9 0 0 1 9 9V{IH}Z"/></clipPath>'
    b = [rect(.5, .5, CW - 1, CH - 1, c["bg"], 9.5, f' stroke="{c["border"]}"'),
         f'<g clip-path="url(#k)">{rect(0, 0, CW, IH, bg)}{picture}</g>',
         rect(1, IH - 2, CW - 2, 5, a),
         f'<circle cx="26" cy="{IH + .5}" r="7" fill="{c["bg"]}" stroke="{a}" stroke-width="4"/>',
         BOLD.text(name, 18, 135, 19, c["ink"]),
         SEMI.text(stack, CW - 18, 135, 12.5, c.get("label", {}).get(line, a), anchor="end")]
    lines = REG.wrap(desc, 14, CW - 36)
    assert len(lines) <= 2, (name, lines)
    b += [REG.text(t, 18, 158 + i * 19, 14, c["soft"]) for i, t in enumerate(lines)]
    return svg(CW, CH, name, css, "".join(b), defs)


if __name__ == "__main__":
    for theme in ("dark", "light"):
        files = {"hero": hero(theme), "stack": board(theme), "workflow": workflow(theme),
                 "litedesk": litedesk(theme)}
        for name, data in files.items():
            (OUT / f"{name}-{theme}.svg").write_text(data, encoding="utf-8")
            print(f"{name}-{theme}.svg  {len(data) / 1024:.0f} KB")
