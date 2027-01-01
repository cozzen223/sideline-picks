"""Hand-drawn flat illustrations, one per product, in the Sideline Picks palette.

Each value is the inside of an <svg viewBox="0 0 400 400">. Used by make_pins.py for the pin artwork
(which the website also shows), so every product gets its own picture instead of a shared sport icon.
Our own artwork only: no Amazon or brand images, no logos.
To add a product, add its slug here; products without art fall back to the sport icon.
"""

N, M, L, O, W = "#13233d", "#1f3a63", "#c9f25c", "#ff6a2b", "#ffffff"
LD, OD, S = "#9cc23a", "#d9531c", "#2b4f84"  # shades

ART = {
    # ---------------- Home fitness ----------------
    "adjustable-weighted-vest": f"""
<path d="M128 58h44q28 60 56 0h44l34 52v232q-100 26-212 0V110z" fill="{L}"/>
<path d="M172 58q28 60 56 0" fill="none" stroke="{N}" stroke-width="10"/>
<path d="M200 118v224" stroke="{LD}" stroke-width="8"/>
<g fill="{O}">{''.join(f'<rect x="{x}" y="{y}" width="56" height="40" rx="8"/>' for y in (150, 202, 254) for x in (126, 218))}</g>
<g fill="{OD}">{''.join(f'<rect x="{x}" y="{y}" width="56" height="8" rx="4"/>' for y in (182, 234, 286) for x in (126, 218))}</g>
<rect x="94" y="300" width="212" height="22" rx="8" fill="{N}"/>
<rect x="186" y="296" width="28" height="30" rx="6" fill="{W}"/>
<text x="200" y="378" text-anchor="middle" font-family="Anton" font-size="34" fill="{W}">+ ADJUSTABLE</text>""",

    "under-desk-walking-pad": f"""
<rect x="70" y="70" width="260" height="16" rx="8" fill="{S}"/>
<rect x="90" y="86" width="14" height="150" fill="{S}"/><rect x="296" y="86" width="14" height="150" fill="{S}"/>
<rect x="150" y="40" width="100" height="30" rx="6" fill="{W}"/><rect x="190" y="70" width="20" height="6" fill="{W}"/>
<path d="M60 300l40-54h220l30 54z" fill="{O}"/>
<path d="M84 296l30-40h196l24 40z" fill="{N}"/>
<g stroke="{M}" stroke-width="4">{''.join(f'<line x1="{120 + i * 34}" y1="260" x2="{104 + i * 38}" y2="294"/>' for i in range(6))}</g>
<rect x="60" y="300" width="290" height="18" rx="9" fill="{OD}"/>
<rect x="290" y="252" width="36" height="12" rx="4" fill="{L}"/>
<g fill="{L}"><ellipse cx="170" cy="276" rx="14" ry="7" transform="rotate(-15 170 276)"/><ellipse cx="236" cy="268" rx="14" ry="7" transform="rotate(-15 236 268)"/></g>
<text x="200" y="372" text-anchor="middle" font-family="Anton" font-size="34" fill="{L}">10K STEPS</text>""",

    "adjustable-dumbbell-set": f"""
<g transform="translate(0 -20)">
<rect x="120" y="186" width="160" height="28" rx="10" fill="{W}"/>
<g fill="{O}"><rect x="60" y="120" width="26" height="160" rx="8"/><rect x="314" y="120" width="26" height="160" rx="8"/></g>
<g fill="{L}"><rect x="88" y="132" width="22" height="136" rx="7"/><rect x="290" y="132" width="22" height="136" rx="7"/></g>
<g fill="{LD}"><rect x="40" y="146" width="18" height="108" rx="6"/><rect x="342" y="146" width="18" height="108" rx="6"/></g>
<rect x="112" y="150" width="10" height="100" rx="4" fill="{N}"/><rect x="278" y="150" width="10" height="100" rx="4" fill="{N}"/>
<circle cx="200" cy="200" r="30" fill="{N}"/><circle cx="200" cy="200" r="20" fill="{L}"/>
<path d="M200 186v14l10 8" stroke="{N}" stroke-width="5" fill="none" stroke-linecap="round"/>
</g>
<g font-family="Anton" font-size="28" fill="{W}" text-anchor="middle"><text x="80" y="330">5</text><text x="140" y="330">15</text><text x="200" y="330">25</text><text x="260" y="330">40</text><text x="320" y="330">52</text></g>
<rect x="60" y="342" width="280" height="8" rx="4" fill="{S}"/><rect x="60" y="342" width="160" height="8" rx="4" fill="{O}"/>""",

    "resistance-band-set": f"""
<g fill="none" stroke-width="22" stroke-linecap="round">
<ellipse cx="200" cy="200" rx="150" ry="70" stroke="{O}" transform="rotate(-18 200 200)"/>
<ellipse cx="200" cy="200" rx="140" ry="58" stroke="{L}" transform="rotate(14 200 200)"/>
<ellipse cx="200" cy="200" rx="120" ry="44" stroke="{W}" transform="rotate(-4 200 200)"/>
</g>
<g transform="translate(70 300) rotate(-20)"><rect x="-40" y="-14" width="80" height="28" rx="14" fill="{N}" stroke="{L}" stroke-width="6"/></g>
<g transform="translate(330 96) rotate(-20)"><rect x="-40" y="-14" width="80" height="28" rx="14" fill="{N}" stroke="{O}" stroke-width="6"/></g>
<text x="200" y="372" text-anchor="middle" font-family="Anton" font-size="32" fill="{W}">LIGHT · MEDIUM · HEAVY</text>""",

    "magnetic-rowing-machine": f"""
<path d="M110 150l40-70" stroke="{S}" stroke-width="12" stroke-linecap="round"/>
<rect x="128" y="50" width="70" height="46" rx="8" fill="{W}"/><rect x="138" y="60" width="50" height="26" rx="4" fill="{N}"/>
<text x="163" y="80" text-anchor="middle" font-family="Anton" font-size="18" fill="{L}">500M</text>
<rect x="40" y="268" width="330" height="22" rx="11" fill="{W}"/>
<circle cx="104" cy="210" r="86" fill="{O}"/><circle cx="104" cy="210" r="62" fill="{N}"/>
<g stroke="{OD}" stroke-width="8">{''.join(f'<line x1="104" y1="210" x2="{104 + 60 * c:.0f}" y2="{210 + 60 * s:.0f}"/>' for c, s in ((1, 0), (.5, .87), (-.5, .87), (-1, 0), (-.5, -.87), (.5, -.87)))}</g>
<circle cx="104" cy="210" r="18" fill="{L}"/>
<path d="M120 204L236 176" stroke="{W}" stroke-width="4" stroke-dasharray="8 6"/>
<rect x="222" y="160" width="64" height="20" rx="10" fill="{L}"/>
<rect x="230" y="236" width="96" height="32" rx="12" fill="{L}"/><rect x="250" y="226" width="56" height="14" rx="7" fill="{LD}"/>
<path d="M176 268l20-40h40" fill="none" stroke="{S}" stroke-width="10" stroke-linecap="round"/>
<rect x="176" y="212" width="48" height="20" rx="6" fill="{O}" transform="rotate(-30 200 222)"/>
<g fill="{S}"><rect x="60" y="286" width="26" height="44" rx="8"/><rect x="336" y="286" width="26" height="44" rx="8"/></g>
<text x="200" y="372" text-anchor="middle" font-family="Anton" font-size="34" fill="{L}">QUIET · FOLDS AWAY</text>""",

    # ---------------- Pickleball ----------------
    "pickleball-paddle-set": f"""
<g transform="rotate(-22 150 190)"><rect x="80" y="60" width="140" height="170" rx="60" fill="{L}"/><rect x="80" y="60" width="140" height="170" rx="60" fill="none" stroke="{N}" stroke-width="8"/><rect x="132" y="226" width="36" height="96" rx="12" fill="{N}"/><rect x="132" y="250" width="36" height="8" fill="{O}"/><rect x="132" y="272" width="36" height="8" fill="{O}"/></g>
<g transform="rotate(22 250 190)"><rect x="180" y="60" width="140" height="170" rx="60" fill="{O}"/><rect x="180" y="60" width="140" height="170" rx="60" fill="none" stroke="{N}" stroke-width="8"/><rect x="232" y="226" width="36" height="96" rx="12" fill="{N}"/><rect x="232" y="250" width="36" height="8" fill="{L}"/><rect x="232" y="272" width="36" height="8" fill="{L}"/></g>
<circle cx="200" cy="320" r="40" fill="{W}"/>
<g fill="{N}"><circle cx="186" cy="306" r="7"/><circle cx="212" cy="310" r="7"/><circle cx="196" cy="332" r="7"/><circle cx="220" cy="332" r="6"/><circle cx="178" cy="326" r="6"/></g>""",

    "outdoor-pickleballs-12-pack": f"""
<rect x="56" y="96" width="288" height="230" rx="22" fill="{M}" stroke="{W}" stroke-width="6"/>
{''.join(f'<g><circle cx="{110 + 90 * (i % 3)}" cy="{160 + 100 * (i // 3)}" r="38" fill="{L if i % 2 == 0 else O}"/>' + ''.join(f'<circle cx="{110 + 90 * (i % 3) + dx}" cy="{160 + 100 * (i // 3) + dy}" r="6" fill="{N}"/>' for dx, dy in ((-14, -12), (12, -14), (0, 4), (-16, 16), (16, 14))) + '</g>' for i in range(6))}
<rect x="130" y="62" width="140" height="44" rx="12" fill="{O}"/>
<text x="200" y="94" text-anchor="middle" font-family="Anton" font-size="30" fill="{W}">x12</text>
<text x="200" y="372" text-anchor="middle" font-family="Anton" font-size="32" fill="{W}">OUTDOOR · 40 HOLES</text>""",

    "pickleball-backpack": f"""
<g transform="rotate(-14 280 120)"><rect x="244" y="22" width="76" height="96" rx="34" fill="{L}" stroke="{N}" stroke-width="6"/><rect x="268" y="110" width="28" height="70" rx="10" fill="{N}"/></g>
<path d="M110 120q0-60 90-60t90 60v210q0 22-22 22H132q-22 0-22-22z" fill="{O}"/>
<path d="M150 70q50-40 100 0" fill="none" stroke="{N}" stroke-width="12" stroke-linecap="round"/>
<rect x="136" y="210" width="128" height="100" rx="18" fill="{OD}"/>
<rect x="136" y="210" width="128" height="18" rx="8" fill="{N}"/>
<rect x="190" y="216" width="20" height="6" rx="3" fill="{L}"/>
<rect x="148" y="140" width="104" height="44" rx="12" fill="{L}"/>
<text x="200" y="171" text-anchor="middle" font-family="Anton" font-size="22" fill="{N}">SHOES</text>
<rect x="290" y="210" width="30" height="80" rx="12" fill="{S}"/><rect x="296" y="196" width="18" height="30" rx="6" fill="{W}"/>""",

    "cooling-towels-4-pack": f"""
<circle cx="300" cy="90" r="40" fill="{O}"/>
<g stroke="{O}" stroke-width="8" stroke-linecap="round">{''.join(f'<line x1="{300 + 54 * c:.0f}" y1="{90 + 54 * s:.0f}" x2="{300 + 70 * c:.0f}" y2="{90 + 70 * s:.0f}"/>' for c, s in ((1, 0), (.7, .7), (0, 1), (-.7, .7), (-1, 0), (-.7, -.7), (0, -1), (.7, -.7)))}</g>
{''.join(f'<rect x="70" y="{150 + 46 * i}" width="220" height="40" rx="12" fill="{col}"/>' for i, col in enumerate((L, W, O, S)))}
{''.join(f'<path d="M80 {170 + 46 * i}q20-12 40 0t40 0t40 0t40 0t40 0" fill="none" stroke="{N}" stroke-width="3" opacity=".35"/>' for i in range(4))}
<g fill="#8fd3ff"><path d="M330 220q14 22 0 32q-14-10 0-32z"/><path d="M350 270q10 16 0 24q-10-8 0-24z"/><path d="M318 300q10 16 0 24q-10-8 0-24z"/></g>
<text x="200" y="372" text-anchor="middle" font-family="Anton" font-size="34" fill="{W}">WET · WRING · SNAP</text>""",

    # ---------------- Golf ----------------
    "premium-golf-balls": f"""
<rect x="64" y="110" width="272" height="110" rx="18" fill="{W}"/>
<rect x="64" y="110" width="272" height="30" rx="14" fill="{O}"/>
<text x="200" y="134" text-anchor="middle" font-family="Anton" font-size="22" fill="{W}">TOUR · 3 BALLS</text>
{''.join(f'<g><circle cx="{120 + 80 * i}" cy="186" r="28" fill="{W}" stroke="{N}" stroke-width="4"/>' + ''.join(f'<circle cx="{120 + 80 * i + dx}" cy="{186 + dy}" r="3" fill="#c7d0dd"/>' for dx in (-12, 0, 12) for dy in (-10, 2, 14)) + '</g>' for i in range(3))}
<circle cx="200" cy="300" r="52" fill="{W}"/>
{''.join(f'<circle cx="{200 + dx}" cy="{300 + dy}" r="5" fill="#c7d0dd"/>' for dx in (-30, -15, 0, 15, 30) for dy in (-24, -8, 8, 24) if dx * dx + dy * dy < 1500)}
<rect x="186" y="352" width="28" height="30" rx="4" fill="{L}"/>""",

    "indoor-putting-green": f"""
<path d="M40 300q160-140 320 0q-160 60-320 0z" fill="{L}"/>
<path d="M60 296q140-110 280 0" fill="none" stroke="{LD}" stroke-width="4" stroke-dasharray="10 10"/>
<ellipse cx="292" cy="268" rx="20" ry="8" fill="{N}"/>
<rect x="290" y="120" width="5" height="150" fill="{W}"/><path d="M295 122l60 22-60 22z" fill="{O}"/>
<circle cx="110" cy="284" r="11" fill="{W}"/>
<path d="M124 282q80-30 150-14" fill="none" stroke="{W}" stroke-width="4" stroke-dasharray="4 10" stroke-linecap="round"/>
<path d="M80 120l22 150" stroke="{S}" stroke-width="8" stroke-linecap="round"/><rect x="82" y="262" width="46" height="16" rx="6" fill="{N}" stroke="{W}" stroke-width="3"/>
<g fill="{W}" opacity=".9"><rect x="150" y="60" width="90" height="56" rx="6"/><rect x="162" y="72" width="66" height="32" fill="#8fd3ff"/></g>
<g fill="{W}"><circle cx="175" cy="96" r="5"/><circle cx="205" cy="90" r="5"/></g>""",

    # ---------------- Gear & gifts ----------------
    "adjustable-roller-skates": f"""
<path d="M120 60h90v150q50 0 90 30q20 20 20 50H100V80q0-20 20-20z" fill="{W}"/>
<path d="M120 60h90v40h-110V80q0-20 20-20z" fill="{O}"/>
<g stroke="{N}" stroke-width="6" stroke-linecap="round">{''.join(f'<line x1="196" y1="{120 + 22 * i}" x2="226" y2="{132 + 22 * i}"/><line x1="226" y1="{120 + 22 * i}" x2="196" y2="{132 + 22 * i}"/>' for i in range(4))}</g>
<rect x="100" y="270" width="230" height="20" rx="8" fill="{N}"/>
<rect x="96" y="250" width="30" height="24" rx="8" fill="{O}"/>
<g>{''.join(f'<circle cx="{cx}" cy="318" r="30" fill="{L}"/><circle cx="{cx}" cy="318" r="12" fill="{N}"/>' for cx in (140, 210, 280))}</g>
<rect x="290" y="242" width="36" height="12" rx="6" fill="{L}"/>
<text x="320" y="110" font-family="Anton" font-size="30" fill="{L}" transform="rotate(12 320 110)">S–L</text>""",

    "nike-v5-rnr": f"""
<path d="M50 260q0-50 40-70l70-40q30-16 50 6l30 34q20 20 60 26q50 8 60 40v24H50z" fill="{W}"/>
<path d="M50 280h310v16q0 18-18 18H68q-18 0-18-18z" fill="{O}"/>
<path d="M50 280h310" stroke="{N}" stroke-width="6"/>
<path d="M110 250q70-10 150-60" fill="none" stroke="{L}" stroke-width="18" stroke-linecap="round"/>
<path d="M120 268q80-8 170-40" fill="none" stroke="{S}" stroke-width="8" stroke-linecap="round"/>
<g stroke="{N}" stroke-width="5" stroke-linecap="round"><line x1="170" y1="160" x2="190" y2="176"/><line x1="186" y1="150" x2="206" y2="166"/><line x1="200" y1="140" x2="220" y2="158"/></g>
<rect x="62" y="226" width="30" height="40" rx="8" fill="{L}"/>
<text x="200" y="370" text-anchor="middle" font-family="Anton" font-size="34" fill="{L}">RETRO RUNNER</text>""",

    "owala-freesip-water-bottle": f"""
<rect x="140" y="110" width="120" height="250" rx="40" fill="{L}"/>
<rect x="140" y="230" width="120" height="130" rx="40" fill="{O}"/>
<rect x="140" y="230" width="120" height="30" fill="{O}"/>
<rect x="148" y="80" width="104" height="44" rx="14" fill="{W}"/>
<path d="M232 84q34-30 40 10q4 30-20 36" fill="none" stroke="{W}" stroke-width="12" stroke-linecap="round"/>
<rect x="176" y="56" width="18" height="34" rx="8" fill="{N}"/>
<rect x="166" y="150" width="14" height="60" rx="7" fill="{W}" opacity=".6"/>
<g fill="#8fd3ff"><circle cx="110" cy="150" r="8"/><circle cx="96" cy="190" r="6"/><circle cx="300" cy="200" r="7"/></g>
<text x="200" y="300" text-anchor="middle" font-family="Anton" font-size="34" fill="{W}">24 OZ</text>""",

    "under-armour-duffle-bag": f"""
<path d="M140 120q60-70 120 0" fill="none" stroke="{N}" stroke-width="18" stroke-linecap="round"/>
<path d="M140 120q60-70 120 0" fill="none" stroke="{S}" stroke-width="8" stroke-linecap="round"/>
<rect x="50" y="130" width="300" height="170" rx="70" fill="{M}" stroke="{W}" stroke-width="6"/>
<path d="M80 150h240" stroke="{W}" stroke-width="5" stroke-dasharray="14 8"/>
<rect x="290" y="168" width="56" height="110" rx="26" fill="{O}"/>
<path d="M300 236q18-14 36 0" fill="none" stroke="{N}" stroke-width="6"/>
<rect x="120" y="196" width="140" height="56" rx="14" fill="{L}"/>
<text x="190" y="234" text-anchor="middle" font-family="Anton" font-size="26" fill="{N}">GAME DAY</text>
<rect x="80" y="292" width="40" height="16" rx="6" fill="{N}"/><rect x="280" y="292" width="40" height="16" rx="6" fill="{N}"/>
<text x="200" y="368" text-anchor="middle" font-family="Anton" font-size="30" fill="{W}">SHOE POCKET</text>""",

    # ---------------- Winter ----------------
    "hand-warmers-bulk-pack": f"""
<g fill="{W}" opacity=".7">{''.join(f'<circle cx="{x}" cy="{y}" r="5"/>' for x, y in ((60, 60), (340, 80), (90, 330), (330, 320), (40, 200), (360, 200)))}</g>
<path d="M90 300V150q0-30 30-30h20V90q0-20 20-20t20 20v30h16V80q0-20 20-20t20 20v40h16V90q0-20 20-20t20 20v80l26-30q16-16 30 0t0 30l-60 80v80z" fill="{S}"/>
<path d="M90 300h190v40H90z" fill="{N}"/>
<rect x="130" y="170" width="110" height="130" rx="16" fill="{O}" transform="rotate(-8 185 235)"/>
<text x="185" y="248" text-anchor="middle" font-family="Anton" font-size="30" fill="{W}" transform="rotate(-8 185 235)">HEAT</text>
<g fill="none" stroke="{L}" stroke-width="7" stroke-linecap="round">
<path d="M160 160q-14-20 0-40t0-40"/><path d="M200 156q-14-20 0-40t0-40"/><path d="M240 160q-14-20 0-40"/></g>""",

    "ski-mug": f"""
<g fill="{W}" opacity=".8">{''.join(f'<circle cx="{x}" cy="{y}" r="4"/>' for x, y in ((60, 80), (320, 60), (350, 140), (50, 180), (80, 320)))}</g>
<path d="M120 130h170v170q0 40-40 40h-90q-40 0-40-40z" fill="{W}"/>
<path d="M290 170h20q36 0 36 40t-36 40h-20" fill="none" stroke="{W}" stroke-width="18"/>
<path d="M120 260l50-56 30 30 40-60 50 66v20q0 10-4 20H124q-4-10-4-20z" fill="{M}"/>
<path d="M194 230l6 4 40-60 14 18-14-6z" fill="{W}"/>
<path d="M120 130h170v24H120z" fill="{O}"/>
<g fill="none" stroke="{W}" stroke-width="7" stroke-linecap="round" opacity=".85"><path d="M170 110q-12-18 0-34t0-34"/><path d="M210 110q-12-18 0-34t0-34"/><path d="M250 110q-12-18 0-34"/></g>
<g stroke="{L}" stroke-width="8" stroke-linecap="round"><line x1="70" y1="360" x2="170" y2="320"/><line x1="90" y1="370" x2="190" y2="330"/></g>""",

    # ---------------- January 2027 picks ----------------
    "slant-board": f"""
<path d="M50 310L330 180v130z" fill="{S}"/>
<path d="M44 300L322 168l14 26L58 326z" fill="{L}"/>
<g stroke="{LD}" stroke-width="7" stroke-linecap="round">{''.join(f'<line x1="{84 + 40 * i}" y1="{289 - 19 * i}" x2="{92 + 40 * i}" y2="{303 - 19 * i}"/>' for i in range(6))}</g>
<rect x="306" y="186" width="24" height="130" rx="6" fill="{W}"/>
<rect x="44" y="310" width="300" height="18" rx="8" fill="{W}"/>
<g transform="rotate(-25 190 220)"><path d="M112 206v-34q0-16 16-16h46q10 24 40 28l46 8q20 4 20 22v8H112z" fill="{O}"/><rect x="108" y="212" width="176" height="18" rx="8" fill="{W}"/></g>
<path d="M112 196L92 60h66l10 116z" fill="{W}"/>
<path d="M250 110q40 14 50 46" fill="none" stroke="{L}" stroke-width="8" stroke-linecap="round"/><path d="M288 152l14 14 10-20z" fill="{L}"/>""",

    "neoprene-dumbbells": f"""
{''.join(f'<g transform="translate({x} {y})"><rect x="44" y="26" width="{w - 88}" height="28" rx="6" fill="{c2}"/><path d="M16 0h32l14 20v40L48 80H16L2 60V20z" fill="{c}"/><path d="M{w - 48} 0h32l14 20v40l-14 20h-32l-14-20V20z" fill="{c}"/></g>' for x, y, w, c, c2 in ((90, 60, 220, L, LD), (70, 160, 260, O, OD), (50, 260, 300, W, "#c9d3e2")))}
<g font-family="Anton" font-size="30" text-anchor="middle" fill="{N}"><text x="122" y="111">3</text><text x="278" y="111">3</text><text x="102" y="211">5</text><text x="298" y="211">5</text><text x="82" y="311">8</text><text x="318" y="311">8</text></g>""",

    "pilates-grip-socks": f"""
{''.join(f'<g transform="translate({x} 40) rotate({r} 60 160)"><path d="M60 0q50 0 52 60q0 40-10 80q-8 40 4 90q10 80-46 84q-56-4-46-84q12-50 4-90q-10-40-10-80Q10 0 60 0z" fill="{c}"/><path d="M12 30Q20 0 60 0t48 30q-48-16-96 0z" fill="{t}"/><path d="M28 268q32 20 64 0" fill="none" stroke="{t}" stroke-width="8"/><g fill="{N}">' + ''.join(f'<circle cx="{34 + 26 * i}" cy="{62 + 30 * j}" r="7"/>' for j in range(7) for i in range(3)) + '</g></g>' for x, r, c, t in ((70, -7, L, O), (212, 7, W, O)))}""",

    "golf-hitting-mat": f"""
<path d="M110 190h180l70 140H40z" fill="{N}"/>
<path d="M120 180h160l66 132H54z" fill="{L}"/>
<path d="M200 184l8 124" stroke="{W}" stroke-width="5" stroke-dasharray="12 10"/>
<g stroke="{LD}" stroke-width="5" stroke-linecap="round">{''.join(f'<path d="M{x} {y}l5-12 5 12"/>' for x, y in ((130, 220), (160, 250), (110, 285), (250, 215), (280, 255), (300, 292), (160, 295), (235, 280)))}</g>
<circle cx="236" cy="240" r="17" fill="{W}"/>
<path d="M90 40l78 186" stroke="{W}" stroke-width="9" stroke-linecap="round"/>
<path d="M80 18l30 70" stroke="{O}" stroke-width="18" stroke-linecap="round"/>
<path d="M160 214l48 14q10 4 6 16l-4 10h-38q-10 0-12-12z" fill="{S}" stroke="{W}" stroke-width="5"/>
<path d="M254 226q50-50 74-120" fill="none" stroke="{O}" stroke-width="7" stroke-dasharray="4 16" stroke-linecap="round"/>""",

    "golf-grip-trainer": f"""
<g transform="rotate(28 200 200)">
<rect x="190" y="230" width="20" height="170" fill="{W}"/>
<path d="M176 10q24-14 48 0l-8 250h-32z" fill="{S}" stroke="{W}" stroke-width="5"/>
<g stroke="{W}" stroke-width="4" opacity=".6">{''.join(f'<line x1="184" y1="{34 + 16 * i}" x2="216" y2="{28 + 16 * i}"/>' for i in range(3))}</g>
<path d="M160 90q40-18 80 0q16 10 10 30q12 10 4 28q10 12 2 28q8 14-4 28q-4 16-20 20h-64q-18-6-18-24q-10-12-2-28q-12-12-2-28q-10-16 2-28q-4-18 12-26z" fill="{L}"/>
<g fill="none" stroke="{LD}" stroke-width="9" stroke-linecap="round"><path d="M164 122q34 16 74-2"/><path d="M162 150q36 16 80-2"/><path d="M164 178q36 16 78-2"/><path d="M168 205q32 14 68-2"/></g>
<path d="M186 92q14 20 4 50" fill="none" stroke="{O}" stroke-width="16" stroke-linecap="round"/></g>
<circle cx="316" cy="306" r="34" fill="{W}"/><g fill="#c9d3e2"><circle cx="306" cy="296" r="4"/><circle cx="322" cy="294" r="4"/><circle cx="314" cy="310" r="4"/><circle cx="330" cy="310" r="4"/></g>""",

    "sports-headbands": f"""
{''.join(f'<g transform="translate(0 {y})"><ellipse cx="200" cy="50" rx="130" ry="36" fill="{d}"/><path d="M70 50v52q0 38 130 38t130-38V50q0 36-130 36T70 50z" fill="{c}"/><path d="M84 92q20 26 116 26t116-26" fill="none" stroke="{d}" stroke-width="5" stroke-dasharray="12 9"/></g>' for y, c, d in ((220, W, "#c9d3e2"), (130, O, OD), (40, L, LD)))}
<g fill="#8fd3ff"><path d="M50 60q-16 24 0 32q16-8 0-32z"/><path d="M350 90q-16 24 0 32q16-8 0-32z"/></g>""",

    "baseball-backpack": f"""
<g transform="rotate(-6 90 200)"><path d="M84 40q14-10 28 0l-4 190H88z" fill="{O}"/><rect x="82" y="228" width="32" height="12" rx="6" fill="{W}"/></g>
<g transform="rotate(6 310 200)"><path d="M288 40q14-10 28 0l-4 190h-20z" fill="{W}"/></g>
<path d="M165 76q0-44 35-44t35 44" fill="none" stroke="{W}" stroke-width="12"/>
<rect x="100" y="70" width="200" height="280" rx="48" fill="{L}"/>
<path d="M118 150q82-60 164 0" fill="none" stroke="{N}" stroke-width="7" stroke-dasharray="14 8"/>
<rect x="128" y="210" width="144" height="112" rx="22" fill="{M}"/>
<circle cx="200" cy="266" r="40" fill="{W}"/><g fill="none" stroke="{O}" stroke-width="6" stroke-dasharray="7 6"><path d="M176 236q22 30 0 60"/><path d="M224 236q-22 30 0 60"/></g>
<rect x="68" y="210" width="42" height="120" rx="16" fill="{S}"/><rect x="290" y="210" width="42" height="120" rx="16" fill="{S}"/>""",

    "hydration-backpack": f"""
<path d="M160 74q0-40 40-40t40 40" fill="none" stroke="{W}" stroke-width="12"/>
<rect x="104" y="70" width="192" height="280" rx="62" fill="{O}"/>
<path d="M136 120q64-40 128 0v90q-64 24-128 0z" fill="{M}"/>
<path d="M200 118q-40 52 0 72q40-20 0-72z" fill="#8fd3ff"/>
<rect x="130" y="238" width="140" height="84" rx="22" fill="{L}"/><path d="M146 262h108" stroke="{N}" stroke-width="7" stroke-dasharray="12 7"/>
<path d="M262 92q76-20 76 60v90q0 34-26 44" fill="none" stroke="#8fd3ff" stroke-width="13" stroke-linecap="round"/>
<rect x="290" y="274" width="34" height="26" rx="8" fill="{W}" transform="rotate(-25 307 287)"/>
<path d="M104 180q-36 20-30 120" fill="none" stroke="{S}" stroke-width="18" stroke-linecap="round"/>""",
}
