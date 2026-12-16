# Poker chip coaster

A smaller coaster styled like a clay poker chip, keeping v4's see-through resin centre and its casting method. Model: [`poker_chip.py`](../poker_chip.py). Renders: `previews/chip_*.png`.

![finished](../previews/chip_hero.png)

## What changes from v4

| | v4 coaster | Poker chip |
|---|---|---|
| Outside | 116 mm | **100 mm** (the standard 4 inch coaster) |
| Window (resin) | 83 mm | **70 mm** |
| Face | raised gate: lip 6.0, chevrons up to 7.8 mm | **one flat face at 5.6 mm**; glyphs, chevrons and lip all flush with it |
| Clear top | 4.6 mm, 1.4 mm below the lip | 4.6 mm, **1.0 mm below the face**, like a chip's recessed inlay |
| Chevrons | 9 raised housings with V frame and lens | 9 **edge spots**: recessed 0.5 mm on the face and down the side, each holding a flush chevron V and lens |
| Between chevrons | 3 segment blocks per bay | 2 narrow **edge stripes** per bay, also wrapping down the side |
| Glyphs | 39, raised 0.6 mm | 39, same show glyphs at 85% size, standing flush in a 0.6 mm recessed track (strokes kept at 0.63 mm) |
| Mug | must fit inside the 83 mm opening | any mug: a base over 70 mm stands on the flat face |

### Why 100 mm

- It is the standard coaster size, and most mug bases (65 to 85 mm) sit happily on it.
- Below about 95 mm the glyph ring gets too small to print cleanly: at 100 mm the glyphs are 85% of v4's and strokes stay at 0.63 mm, the same as v4.
- A 70 mm window keeps the resin as the main feature (70% of the width, a typical chip inlay proportion).

## The resin is unchanged

Same heights and the same two pours as v4, so cure times, mixing and the mica stay as they are:

- Tinted layer 0.3 to 2.6 mm, **wavelets** ripples on top (2.0 to 3.2 mm), locking into the groove 0.8 to 2.0 mm up the wall.
- Clear poured flat to 4.6 mm, at least 1.4 mm over the highest crest.
- The chip is laid **face down** on the silicone mould; the boss with the ripples pushes into the window and the inner lip seals on the flat rim round it. Pour tinted into the open back, demould, turn over, pour clear.

| Per coaster | v4 | Poker chip |
|---|---|---|
| Tinted | 12.6 ml | **9.0 ml** |
| Clear | 10.8 ml | **7.7 ml** |
| Silicone (one mould) | 80 ml | **51 ml** |
| Filament (100% solid) | 39 g PETG | **26 g** |

Figures from `volumes_chip.txt` (written by the model) and `volumes_wavelets.txt`. For 8 coasters that is about 72 ml tinted and 62 ml clear: one JDiction 32 oz kit covers it easily.

![mould section](../previews/chip_mould_section.png)

The mould face only needs a 1 mm relief round the lip seat (the chip face is flat, nothing stands proud), so the mould is shallower: box 110 mm across, master 10.7 mm tall.

## Build notes (differences from the v4 guide)

1. **Print** `poker_chip_plate_4.3mf` (or `_single` for a test) face up, no supports, PETG at 0.12 mm. Print `mould_master_chip.3mf` at 0.08 mm and seal the ripple floor as for v4.
2. **Paint**: gate grey base; glyph track dark with a wash, then drybrush the flush glyph tops light (a flat sponge or the side of a brush catches only the tops). Edge spots chevron orange, frames grey, lenses amber. Stripes silver or pale grey. The recess edges give crisp lines, so no masking. Satin clear over the rim; keep the lip face clean where it seals on the mould.
3. **Cast** as v4 steps 4 and 5, with the volumes above.
4. **Back**: cork ring **98 mm outside, 72 mm inside** (clear of the window by 1 mm all round). The cork jig and template are still sized for v4 (114/88); they need those two radii changed.

## Not covered yet

- The display holder is sized for the 116 mm coaster. Chips stack well (see `previews/chip_stack.png`), so a stack may be the display; a chip-sized holder would be a small change to `holder.py`.
- Costing: only the resin, silicone and filament amounts above change; nothing new to buy.
