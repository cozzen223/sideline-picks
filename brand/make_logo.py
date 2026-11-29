#!/usr/bin/env python3
"""Generates the Sideline Picks 'Sideline Stripe' logo files (text converted to outlines)."""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

FONT = TTFont("/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf")
GS = FONT.getGlyphSet()
CMAP = FONT.getBestCmap()
UPM = FONT["head"].unitsPerEm
CAP = FONT["OS/2"].sCapHeight or 0.72 * UPM
OUT = Path(__file__).parent / "out"
OUT.mkdir(exist_ok=True)

NAVY, LIME, ORANGE, WHITE = "#13233d", "#c9f25c", "#ff6a2b", "#ffffff"
SKEW = -10  # degrees, gives the italic lean


def text_path(text, size, x, baseline, tracking=0.01):
    """Return (svg path d, advance width) for text set at font size `size`."""
    s = size / UPM
    pen = SVGPathPen(GS)
    cx = x
    for ch in text:
        g = CMAP[ord(ch)]
        tp = TransformPen(pen, (s, 0, 0, -s, cx, baseline))
        GS[g].draw(tp)
        cx += GS[g].width * s + tracking * size
    return pen.getCommands(), cx - x - tracking * size


def cap_h(size):
    return CAP / UPM * size


def wordmark(size, x, baseline, side_color, picks_color, block=None, gap=0.16):
    d1, w1 = text_path("SIDELINE", size, x, baseline)
    px = x + w1 + gap * size
    pad = 0.12 * size
    parts = []
    if block:
        top = baseline - cap_h(size) - pad * 0.9
        parts.append(f'<rect x="{px:.1f}" y="{top:.1f}" width="0" height="0" fill="{block}" id="blk"/>')
        px += pad
    d2, w2 = text_path("PICKS", size, px, baseline)
    if block:
        parts[0] = (f'<rect x="{px - pad:.1f}" y="{top:.1f}" width="{w2 + 2 * pad:.1f}" '
                    f'height="{cap_h(size) + 1.8 * pad:.1f}" fill="{block}"/>')
        end = px + w2 + pad
    else:
        end = px + w2
    parts.append(f'<path d="{d1}" fill="{side_color}"/>')
    parts.append(f'<path d="{d2}" fill="{picks_color}"/>')
    return "\n".join(parts), end - x


def skew_group(inner, origin_y):
    import math
    t = math.tan(math.radians(SKEW))
    # skew around the baseline so letters lean right without shifting
    return f'<g transform="matrix(1 0 {t:.4f} 1 {-t * origin_y:.2f} 0)">{inner}</g>'


def svg(w, h, body, bg=None):
    rect = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="Sideline Picks">{rect}{body}</svg>\n')


def full_logo(dark):
    size, x0, base = 120, 40, 150
    inner, width = wordmark(size, x0, base,
                            WHITE if dark else NAVY,
                            LIME if dark else NAVY,
                            block=None if dark else LIME)
    W = int(x0 * 2 + width + 30)
    dash_y = base + 40
    L = (W - x0 - 10) - x0
    x2 = x0 + int((L + 18) // 58) * 58 - 18
    dash = (f'<line x1="{x0}" y1="{dash_y}" x2="{x2}" y2="{dash_y}" stroke="{ORANGE}" '
            f'stroke-width="10" stroke-dasharray="40 18"/>')
    H = dash_y + 40
    return svg(W, H, skew_group(inner, base) + dash, NAVY if dark else None)


def header_logo():
    """Compact wordmark for the site header (on navy), no stripe."""
    size, base = 40, 44
    inner, width = wordmark(size, 2, base, WHITE, LIME)
    W = int(width + 14)
    return svg(W, 56, skew_group(inner, base))


def icon(rounded):
    S = 1000
    bg = (f'<rect width="{S}" height="{S}" rx="{213 if rounded else 0}" fill="{NAVY}"/>')
    line = (f'<line x1="300" y1="140" x2="300" y2="860" stroke="{LIME}" stroke-width="44" '
            f'stroke-dasharray="100 56"/>')
    size = 400
    d, w = text_path("SP", size, 0, 0, tracking=0.02)
    x = 630 - w / 2
    base = 500 + cap_h(size) / 2
    d, w = text_path("SP", size, x, base, tracking=0.02)
    letters = skew_group(f'<path d="{d}" fill="{WHITE}"/>', base)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{S}" height="{S}" viewBox="0 0 {S} {S}" '
            f'role="img" aria-label="Sideline Picks">{bg}{line}{letters}</svg>\n')


files = {
    "sideline-picks-logo.svg": full_logo(dark=False),
    "sideline-picks-logo-on-navy.svg": full_logo(dark=True),
    "sideline-picks-header.svg": header_logo(),
    "sideline-picks-icon.svg": icon(rounded=False),
    "favicon.svg": icon(rounded=True),
}
for name, content in files.items():
    (OUT / name).write_text(content)
print("wrote", ", ".join(files))
