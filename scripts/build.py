"""Builds every SVG on the profile.

    python scripts/build.py

Deterministic: the same fonts give the same files, byte for byte.
"""
import html
import json
import os
import random

from svgtext import face

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ASSETS = os.path.join(ROOT, "assets")
ICONS = json.load(open(os.path.join(os.path.dirname(__file__), "icons.json")))

# arkanji.com's dark theme: warm ink, paper text, one orange accent.
PAPER, SUNK = "#0f0d0b", "#1a1714"
INK, SOFT, FAINT = "#eee7db", "#bdb4a6", "#a0988c"
ACCENT, QUIET, PALE = "#ff6a3d", "#e2552a", "#ffb79f"
RULE = "rgba(238,231,219,.13)"

DISP_B = lambda: face("ThmanyahSerifDisplay-Bold")
DISP_M = lambda: face("ThmanyahSerifDisplay-Medium")
DISP_R = lambda: face("ThmanyahSerifDisplay-Regular")
SANS_L = lambda: face("ThmanyahSans-Light")
SANS_R = lambda: face("ThmanyahSans-Regular")
SANS_M = lambda: face("ThmanyahSans-Medium")
MONO = lambda: face("IBMPlexMono-400-latin")



# The hamza: the mark on every Arkanji site. Its own box is 836.2 × 984.2.
HAMZA = ("M29.6,955.6L59.2,992.6L740,792.8L865.8,526.4L821.4,500.5C703,533.8 555,563.4 414.4,563.4"
         "C325.6,563.4 259,526.4 251.6,467.2C244.2,408 310.8,371 407,371C525.4,371 636.4,422.8 717.8,496.8"
         "L758.5,489.4C795.5,400.6 814,311.8 791.8,223C754.8,75 636.4,8.4 488.4,8.4"
         "C296,8.4 140.6,178.6 125.8,393.2C114.7,563.4 185,689.2 288.6,763.2Z")

BASE_CSS = """
.rise{animation:rise 1.1s cubic-bezier(.16,1,.3,1) both}
@keyframes rise{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
.pulse{animation:pulse 2.4s ease-in-out infinite;transform-box:fill-box;transform-origin:center}
@keyframes pulse{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.35;transform:scale(.7)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""


def T(fc, text, x, y, size, anchor="start", fill=INK, tracking=0, attrs=""):
    d = fc.path(text, x, y, size, anchor, tracking)
    return f'<path d="{d}" fill="{fill}"{(" " + attrs) if attrs else ""}/>'


def wrap(fc, text, size, max_w):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if cur and fc.width(trial, size) > max_w:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + ([cur] if cur else [])


def icon(name, x, y, size, fill):
    s = size / 24
    return f'<path d="{ICONS[name]}" fill="{fill}" transform="translate({x:.1f} {y:.1f}) scale({s:.3f})"/>'


def hamza(x, y, size, fill=ACCENT):
    """The mark, `size` tall, centred in a square whose top-left is (x, y)."""
    k = size / 984.2
    dx = x + (size - 836.2 * k) / 2 - 29.6 * k
    return f'<path d="{HAMZA}" fill="{fill}" transform="translate({dx:.2f} {y - 8.4 * k:.2f}) scale({k:.5f})"/>'


def arrow(x, y, size, color, way="ne", width=2):
    """↗ and ← drawn as strokes: neither glyph is in the fonts.
    (x, y) is the bottom-left corner of the arrow's square."""
    s = size
    if way == "ne":
        d = f"M{x} {y}L{x + s} {y - s}M{x + s * .3} {y - s}H{x + s}V{y - s * .7}"
    else:  # west, the reading direction of an RTL list
        d = f"M{x + s} {y - s / 2}H{x}M{x + s * .4} {y - s * .9}L{x} {y - s / 2}L{x + s * .4} {y - s * .1}"
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" '
            'stroke-linecap="round" stroke-linejoin="round"/>')


def svg(w, h, body, title, css="", defs="", pad=0, rx=22, bg=PAPER):
    """A dark panel, inset by `pad` so cards placed side by side keep a gap."""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{html.escape(title)}"><title>{html.escape(title)}</title>'
            f'<style>{BASE_CSS}{css}</style><defs>{defs}'
            f'<clipPath id="panel"><rect x="{pad}" y="{pad}" width="{w - 2 * pad}" height="{h - 2 * pad}" rx="{rx}"/></clipPath></defs>'
            f'<rect x="{pad}" y="{pad}" width="{w - 2 * pad}" height="{h - 2 * pad}" rx="{rx}" fill="{bg}"/>'
            f'<g clip-path="url(#panel)">{body}</g>'
            f'<rect x="{pad + .5}" y="{pad + .5}" width="{w - 2 * pad - 1}" height="{h - 2 * pad - 1}" rx="{rx}" '
            f'fill="none" stroke="{RULE}"/></svg>')


def write(name, content):
    path = os.path.join(ASSETS, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def label(x_left, x_right, y, ar, en, dot=False):
    """A section label: Arabic in gold on the right, English in mono on the left."""
    out = T(DISP_B(), ar, x_right, y, 28, "end", ACCENT)
    lx = x_left
    if dot:
        out += f'<circle class="pulse" cx="{lx + 5}" cy="{y - 7}" r="5" fill="{ACCENT}"/>'
        lx += 22
    out += T(MONO(), en, lx, y - 1, 15, "start", FAINT, 2.2)
    return out


# ── Hero ──────────────────────────────────────────────────────────────────

def hero():
    W, H = 1200, 600
    rnd = random.Random(7)
    dust = "".join(
        f'<circle cx="{rnd.uniform(60, W - 60):.0f}" cy="{rnd.uniform(H * .45, H - 30):.0f}" '
        f'r="{rnd.uniform(.7, 2.1):.1f}" fill="{PALE}" class="mote" '
        f'style="animation-duration:{rnd.uniform(7, 15):.1f}s;animation-delay:-{rnd.uniform(0, 15):.1f}s"/>'
        for _ in range(26))
    defs = ('<radialGradient id="ember" cx="50%" cy="104%" r="78%">'
            f'<stop offset="0" stop-color="{ACCENT}" stop-opacity=".34"/>'
            f'<stop offset=".45" stop-color="{ACCENT}" stop-opacity=".08"/>'
            f'<stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/></radialGradient>')
    css = """
.flicker{animation:flicker 5s ease-in-out infinite}
@keyframes flicker{0%,100%{opacity:1}18%{opacity:.82}22%{opacity:.95}47%{opacity:.78}52%{opacity:.92}74%{opacity:.85}}
.mote{animation:mote linear infinite;opacity:0}
@keyframes mote{0%{opacity:0;transform:translateY(0)}15%{opacity:.75}100%{opacity:0;transform:translateY(-190px)}}
.d1{animation-delay:.1s}.d2{animation-delay:.3s}.d3{animation-delay:.6s}.d4{animation-delay:.9s}.d5{animation-delay:1.1s}
"""
    body = (
        f'<rect width="{W}" height="{H}" fill="url(#ember)" class="flicker"/>{dust}'
        + f'<g class="rise d1">{hamza(W / 2 - 32, 54, 64)}</g>'
        + T(DISP_B(), "وليد أركنجي", W / 2, 300, 136, "middle", INK, 0, 'class="rise d2"')
        + T(SANS_M(), "WALEED ARKANJI", W / 2, 386, 24, "middle", SOFT, 9, 'class="rise d3"')
        + T(SANS_R(), "Product and AI advisor", W / 2, 424, 23, "middle", ACCENT, .3, 'class="rise d3"')
        + T(DISP_R(), "أبني بصمت، أفكّر بصوت عالٍ.", W / 2, 500, 42, "middle", INK, 0, 'class="rise d4"')
        + T(SANS_R(), "I build in silence. I think out loud.", W / 2, 545, 23, "middle", FAINT, .3, 'class="rise d5"')
    )
    write("hero.svg", svg(W, H, body, "Waleed Arkanji · وليد أركنجي — Product and AI advisor. I build in silence. I think out loud.",
                          css, defs, rx=26))


# ── Link pills ────────────────────────────────────────────────────────────

def pills():
    H = 76
    items = [
        ("site", "arkanji.com", lambda x: hamza(x, 25, 26)),
        ("x", "@WaleedArkanji", lambda x: icon("x", x + 2, 28, 22, ACCENT)),
        ("linkedin", "in/arkanji", lambda x: (
            f'<rect x="{x}" y="25" width="26" height="26" rx="6" fill="{ACCENT}"/>'
            + T(SANS_M(), "in", x + 13, 45, 19, "middle", PAPER))),
        ("tools", "Tools", lambda x: icon("gumroad", x + 1, 26, 24, ACCENT)),
    ]
    for key, text, mark in items:
        tw = SANS_M().width(text, 24)
        W = int(28 + 26 + 14 + tw + 22 + 13 + 28)
        body = (mark(28)
                + T(SANS_M(), text, 68, 46, 24, "start", INK)
                + arrow(W - 28 - 13, 45, 13, QUIET))
        write(f"links/{key}.svg", svg(W, H, body, text, rx=H / 2, bg=SUNK))


# ── iWork Studio feature ──────────────────────────────────────────────────

def iwork():
    W, H = 1200, 460
    chips, x = "", 56
    for name, color in [("Numbers", "#34c759"), ("Keynote", "#0a84ff"), ("Pages", "#ff9f0a")]:
        w = SANS_M().width(name, 19) + 56
        chips += (f'<rect x="{x}" y="304" width="{w:.0f}" height="44" rx="22" fill="{SUNK}" stroke="{RULE}"/>'
                  f'<circle cx="{x + 22}" cy="326" r="6" fill="{color}"/>'
                  + T(SANS_M(), name, x + 38, 333, 19, "start", INK))
        x += w + 12
    body = (
        label(56, W - 56, 76, "أحدث إطلاق", "01 — NOW SHIPPING", dot=True)
        + f'<rect x="56" y="104" width="{W - 112}" height="1" fill="{RULE}"/>'
        + T(DISP_B(), "iWork Studio", 52, 214, 88, "start", INK)
        + T(SANS_R(), "The safe way to let AI edit your Numbers, Keynote and Pages files.", 56, 264, 25, "start", SOFT)
        + chips
        + f'<rect x="56" y="388" width="{W - 112}" height="1" fill="{RULE}"/>'
        + T(MONO(), "MCP SERVER + SKILL · ARABIC READY · EVERY EDIT UNDOABLE", 56, 424, 14, "start", FAINT, 2)
        + T(MONO(), "github.com/Arkanji/iwork-studio", W - 56 - 22, 424, 15, "end", QUIET, .5)
        + arrow(W - 56 - 11, 424, 11, QUIET, width=1.6)
    )
    write("iwork.svg", svg(W, H, body, "iWork Studio — the safe way to let AI edit your Numbers, Keynote and Pages files"))


# ── Project cards ─────────────────────────────────────────────────────────

def project(fname, idx, name, desc, tags, mark):
    W, H, P = 600, 346, 6
    lines = wrap(SANS_R(), desc, 21, W - 2 * P - 92)
    text = "".join(T(SANS_R(), ln, 50, 184 + i * 31, 21, "start", SOFT) for i, ln in enumerate(lines[:3]))
    chips, x = "", 50
    for tag in tags:
        w = MONO().width(tag, 13, 1) + 28
        chips += (f'<rect x="{x}" y="278" width="{w:.0f}" height="32" rx="16" fill="{SUNK}" stroke="{RULE}"/>'
                  + T(MONO(), tag, x + 14, 299, 13, "start", QUIET, 1))
        x += w + 8
    body = (f'<circle cx="74" cy="72" r="26" fill="{SUNK}" stroke="{RULE}"/>{mark}'
            + T(MONO(), idx, W - 50 - 22, 79, 13, "end", QUIET, 2)
            + arrow(W - 50 - 11, 79, 11, QUIET, width=1.6)
            + T(DISP_B(), name, 48, 146, 38, "start", INK)
            + text + chips)
    write(fname, svg(W, H, body, f"{name} — {desc}", pad=P))


# ── Principles ──────────────────────────────────────────────────────────────

def element(kind, cx, cy, s=22):
    """The four alchemical elements the blog's README uses: 🜂 🜄 🜁 🜃."""
    up = kind in ("fire", "air")
    pts = (f"{cx},{cy - s} {cx + s * 1.1},{cy + s * .8} {cx - s * 1.1},{cy + s * .8}" if up
           else f"{cx},{cy + s} {cx + s * 1.1},{cy - s * .8} {cx - s * 1.1},{cy - s * .8}")
    bar = ""
    if kind in ("air", "earth"):
        by = cy + (s * .15 if up else -s * .15)
        bar = f'<line x1="{cx - s * .95}" y1="{by}" x2="{cx + s * .95}" y2="{by}"/>'
    return (f'<g fill="none" stroke="{ACCENT}" stroke-width="2" stroke-linejoin="round">'
            f'<polygon points="{pts}"/>{bar}</g>')


def principles():
    W, H = 1200, 470
    cols = [  # right to left, as an Arabic reader meets them
        ("fire", "البناء بصمت", "SILENT BUILDING", "The work happens in the cave, not on the timeline."),
        ("water", "هوس البساطة", "SIMPLICITY", "The best products feel inevitable. Delete until only essence remains."),
        ("air", "العمل الفوضوي", "MESSY WORK", "Talk. Build. Observe. No frameworks. No ceremony."),
        ("earth", "المخرجات تتكلم", "OUTPUT SPEAKS", "Don't announce. Ship. Let the thing itself do the talking."),
    ]
    cw = (W - 112) / 4
    body = label(56, W - 56, 76, "المبادئ", "02 — PRINCIPLES")
    body += f'<rect x="56" y="104" width="{W - 112}" height="1" fill="{RULE}"/>'
    for i, (kind, ar, en, desc) in enumerate(cols):
        cx = W - 56 - cw * (i + .5)
        body += '<g>' + element(kind, cx, 170)
        body += T(DISP_B(), ar, cx, 258, 34, "middle", INK)
        body += T(MONO(), en, cx, 292, 13, "middle", QUIET, 2.5)
        for j, ln in enumerate(wrap(SANS_R(), desc, 21, cw - 40)[:3]):
            body += T(SANS_R(), ln, cx, 346 + j * 31, 21, "middle", SOFT)
        body += "</g>"
        if i:
            body += f'<rect x="{W - 56 - cw * i:.0f}" y="140" width="1" height="276" fill="{RULE}"/>'
    write("principles.svg", svg(W, H, body, "Principles — silent building, simplicity, messy work, output speaks"))


# ── Tools ─────────────────────────────────────────────────────────────────

def stack():
    W, H = 1200, 290
    tools = [("claude", "Claude"), ("python", "Python"), ("typescript", "TypeScript"), ("hugo", "Hugo"),
             ("cloudflare", "Cloudflare"), ("obsidian", "Obsidian"), ("metabase", "Metabase"),
             ("posthog", "PostHog"), ("figma", "Figma"), ("apple", "Apple")]
    cw = (W - 112) / len(tools)
    css = ".lit{animation:lit 10s ease-in-out infinite}@keyframes lit{0%,8%,100%{fill:" + SOFT + "}4%{fill:" + ACCENT + "}}"
    body = label(56, W - 56, 76, "العدّة", "03 — TOOLS I THINK WITH")
    body += f'<rect x="56" y="104" width="{W - 112}" height="1" fill="{RULE}"/>'
    for i, (key, name) in enumerate(tools):
        cx = 56 + cw * (i + .5)
        body += (f'<g class="lit" style="animation-delay:{i:.0f}s" fill="{SOFT}">'
                 f'<path d="{ICONS[key]}" transform="translate({cx - 20:.1f} 150) scale({40 / 24:.3f})"/></g>'
                 + T(SANS_R(), name, cx, 234, 18, "middle", FAINT))
    write("stack.svg", svg(W, H, body, "Tools: " + ", ".join(n for _, n in tools), css))


# ── Footer ────────────────────────────────────────────────────────────────

def footer():
    W, H = 1200, 330
    css = (".caret{animation:caret 1.1s steps(1) infinite}@keyframes caret{50%{opacity:0}}")
    en = "Outputs speak."
    ew = SANS_M().width(en, 20, 1)
    body = (T(DISP_R(), "“إذا حذفتَ الجملة ولم يلاحظ أحد — احذفها.”", W / 2, 140, 44, "middle", INK)
            + T(MONO(), "— THE DELETION TEST", W / 2 - 8, 190, 14, "end", QUIET, 2.5)
            + T(SANS_M(), "اختبار  الحذف", W / 2 + 8, 191, 17, "start", QUIET)
            + f'<rect x="{W / 2 - 24}" y="226" width="48" height="1" fill="{RULE}"/>'
            + T(SANS_M(), en, W / 2 - 8, 274, 20, "middle", FAINT, 1)
            + f'<rect class="caret" x="{W / 2 + ew / 2 - 2:.0f}" y="256" width="10" height="22" fill="{ACCENT}"/>')
    write("footer.svg", svg(W, H, body, "If you delete the sentence and nobody notices, delete it. Outputs speak.",
                            css))


def main():
    hero()
    pills()
    iwork()
    project("card-metabase.svg", "OPEN SOURCE", "metabase-mcp-server",
            "Read-only MCP server for Metabase. Fourteen tools that let an AI agent query your databases "
            "through the Model Context Protocol.",
            ["TYPESCRIPT", "MCP", "METABASE"], icon("metabase", 61, 59, 26, ACCENT))
    project("card-blog.svg", "BLOG", "arkanji.com",
            "My blog, in Arabic. Short essays on building products and working with AI.",
            ["ARABIC", "PRODUCT", "AI"], hamza(61, 59, 26))
    principles()
    stack()
    footer()


if __name__ == "__main__":
    main()
