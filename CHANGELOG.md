# Changelog

Only version 4 is in this repo. Versions 1 to 3 were never committed; they are summarised here from the build guide and project notes.

## Poker chip coaster (16 December 2026)

- New, smaller coaster in poker chip style beside v4: `poker_chip.py` -> `poker_chip.stl` / `.3mf`, `mould_master_chip.*`, `volumes_chip.txt`; renders from `render_chip.py` and `render_chip.js`. Write-up in `docs/poker-chip.md`.
- 100 mm across, 70 mm window, one flat face at 5.6 mm. The 9 chevrons become edge spots recessed 0.5 mm on the face and down the side, each with a flush chevron V and lens; 2 edge stripes between each pair. The 39 show glyphs at 85% size stand flush in a recessed track, strokes kept at 0.63 mm.
- Resin unchanged from v4 (same heights, groove and casting method) with the wavelets ripples: tinted 9.0 ml and clear 7.7 ml each; clear sits 1.0 mm below the face. Mould 51 ml of silicone, 1 mm relief only. Cork ring 98/72 mm.
- 4-cavity mould master in one piece, `mould_master_chip_4up.3mf` (Charlimit: cast about 8 at a time, as many as fit, no tiles): 212 x 212 mm, the most that fits the 256 mm bed. 227 ml of silicone per mould; two moulds from the one master cast 8 at once (454 ml).

## v4, even small-wave ripple variant (6 December 2026)

- Third mould master, `mould_master_wavelets.stl` / `.3mf`: an even field of small waves over the whole surface, no centre. 28 wavelets 3.4 to 4.6 mm long, all heading within 25 degrees of one direction, so the crests read as a pool ruffled by a light breeze.
- Same limits: mean 2.6 mm, crests at most 3.2 mm, troughs down to 2.01 mm, at least 2.42 mm at the wall. Same epoxy volumes; 80 ml of silicone.
- `ripples_show.py` is now `ripple_variants.py`, building both variants (the show pattern is unchanged). `previews/ripples_compare.png` shows all three side by side.

## v4, show-style ripple variant (6 December 2026)

- New mould master beside the existing one, `mould_master_show.stl` / `.3mf`, from `ripples_show.py` (now `ripple_variants.py`). Only the rippled end of the boss changes; the ring, lip seat, relief, box and build steps are the same.
- Ripples like the show's event horizon: a main centre a little off the middle plus three weaker off-centre sources that interfere with it, spacing that widens outwards and wanders, rings that wobble off true circles, and crest height that varies around each ring. `SEED` gives a different pattern of the same kind.
- Same limits as v4: mean 2.6 mm, crests no higher than 3.2 mm (1.4 mm of clear over them), troughs down to 1.86 mm (tinted at least 1.56 mm thick), at least 2.5 mm at the wall so the locking groove stays covered. Tinted 12.6 ml and clear 10.8 ml each, as before; about 82 ml of silicone.
- Previews (`previews/ripples_compare.png`, `previews/preview_finished_show.png`) show the ripple layer in pearl/blue mica, chosen instead of transparent dye: it reads through sheen on the ripple slopes rather than depth of colour.

## v4 (1 December 2026), first commit

- The tinted ripple layer is cast inside the ring: the ring is laid upside down on a silicone mould whose boss (0.2 mm oversize) carries the ripples, and the inner lip seals on the mould's flat rim. A 2.5 mm relief keeps the glyphs and chevrons off the silicone.
- Tinted epoxy (about 13 ml, 0.3 to 2.6 mm, ripples ±0.6 mm) is poured into the open back and locks into a groove 0.8 to 2.0 mm up the inside wall. Turned over, clear epoxy (about 11 ml) is poured flat to 4.6 mm.
- No ledge and no separate disc. Mould takes 80 ml of silicone. Supplies and costing unchanged (A$258.98 for 8).

## v3 (1 December 2026), superseded

- Ripples moved to the top of the tinted layer, under clear, so the mug sits on a flat surface.
- Tinted disc (11 ml) cast on its own in a silicone mould from a printed plug master, flipped onto a 1.5 mm ledge in the ring, then clear (9 ml) poured flat to 4.6 mm, keyed into a groove at 3.2 to 4.2 mm.

## v2 (22 November 2026), superseded

- Open PETG gate ring with a key groove and a see-through tinted epoxy disc (23 ml) cast in a platinum silicone mould from a printed master, ripples on the underside.
- The 39 glyphs from the show, traced from SGC.Alex's Wikimedia Commons drawings (CC BY-SA 3.0).
- FolkArt craft acrylics instead of Citadel; cork backing ring 114/88 mm. Costing A$258.98 for 8.

## v1 (21 November 2026), superseded

- Tray coaster with a printed ripple floor, constellation-style glyphs drawn for the project, Citadel paints. Costing A$290.13 for 8.
