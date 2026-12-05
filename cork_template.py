#!/usr/bin/env python3
"""A4 cutting template: two cork rings per sheet (114 mm outside, 88 mm inside), with a 100 mm check line.
The middle stays open so the see-through disc isn't covered; the ring sits under the gate only."""
import sg1_coaster as c
D = 2 * c.R_OUT - 2.0               # 1 mm inset all round so the cork doesn't show
DI = 2 * (c.R_POOL + 2.5)           # 2.5 mm clear of the pool wall, so the cork never shows through the disc
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 210 297">
<rect width="210" height="297" fill="white"/>
<g fill="none" stroke="black" stroke-width="0.3">
<circle cx="105" cy="75" r="{D/2}"/><circle cx="105" cy="75" r="{DI/2}"/>
<circle cx="105" cy="205" r="{D/2}"/><circle cx="105" cy="205" r="{DI/2}"/>
<path d="M100 75h10M105 70v10M100 205h10M105 200v10" stroke-width="0.2"/>
<path d="M55 287h100M55 284v6M155 284v6"/>
</g>
<text x="105" y="282" font-family="sans-serif" font-size="4" text-anchor="middle">Print at 100%: this line must measure 100 mm. Rings {D:.0f} mm outside, {DI:.0f} mm inside.</text>
</svg>'''
open("cork_template.svg", "w").write(svg)
print("cork_template.svg", D, DI)
