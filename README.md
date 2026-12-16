# Stargate coaster set

Gate-ring coaster, 116 mm across. The printed ring is open in the middle. It is laid upside down on a silicone mould (cast from a printed master) whose boss carries the ripples; tinted epoxy poured in from the back sets against them and locks into a groove. Turned over, the ripples are on top, and clear epoxy poured over them sets flat for the mug.
Build guide, paint spec and costing are in [docs/build-guide.md](docs/build-guide.md), exported from the project doc "Stargate coaster set: design, build guide and costing". Version history is in [CHANGELOG.md](CHANGELOG.md).

| File | What it is |
|---|---|
| `sg1_coaster.py` | The model. Parameter table at the top; run it to regenerate the STL, 3MF and `volumes.txt` |
| `glyph_import.py`, `glyphs_show/`, `glyphs_show.json` | The 39 show glyphs: Commons images and the outlines made from them (see Credits) |
| `render.py` | Previews, dimensioned drawing and glyph sheet in `previews/` |
| `bambu3mf.py`, `bambu_project_settings.config` | Bambu Studio project writer and settings, from `tristancode/3d-print-settings` |
| `cork_template.py` / `cork_template.svg` | A4 cutting template for the cork backing rings (114 mm outside, 88 mm inside) |
| `sg1_coaster.stl` | One ring |
| `mould_master.stl`, `mould_master.3mf` | Master for the silicone mould: rippled pit, lip seat and gate relief, with its own pouring box |
| `ripple_variants.py` | Alternative ripple patterns for the mould: `show` (uneven, off-centre, wobbly) and `wavelets` (an even field of small waves). Run it to regenerate the files below |
| `mould_master_show.*`, `mould_master_wavelets.*`, `volumes_show.txt`, `volumes_wavelets.txt` | Mould masters for those patterns (same ring, steps and box as `mould_master`), and their volumes |
| `sg1_coaster_single.3mf` | Bambu Studio project, one ring (test print) |
| `sg1_coaster_plate_4.3mf` | Bambu Studio project, four rings on one plate |
| `volumes.txt` | Sizes and epoxy and silicone volumes written by the model |
| `previews/` | Renders, dimensioned drawing, mould section and glyph sheet; `ripples_compare.png` and `preview_finished_<variant>.png` for the ripple variants |
| `docs/build-guide.md` | Design, paint spec, build guide and costing |
| `poker_chip.py` | **Poker chip coaster**: 100 mm, flat face, edge-spot chevrons, same resin as v4 with the wavelets ripples. See [docs/poker-chip.md](docs/poker-chip.md) |
| `poker_chip.stl`, `poker_chip_single.3mf`, `poker_chip_plate_4.3mf` | The chip, and Bambu Studio projects (one, and four on a plate) |
| `mould_master_chip.stl`, `.3mf`, `volumes_chip.txt` | Its mould master (wavelets, 70 mm window) and its resin and silicone volumes |
| `mould_master_chip_4up.3mf` | 4-cavity master in one piece (212 mm, the most that fits the bed); pour two moulds from it to cast 8 at once. The STL (44 MB) is not committed: run `poker_chip.py` |
| `render_chip.py`, `render_chip.js` | Chip previews: top views, drawing and mould section; 3/4 views with three.js (`npm install three playwright`) |

Needs Python 3 with `numpy shapely manifold3d scipy pillow matplotlib`:

    uv run --with numpy,shapely,manifold3d python sg1_coaster.py
    uv run --with numpy,shapely,manifold3d,scipy,pillow,matplotlib python render.py
    uv run --with numpy,shapely,manifold3d,scipy,pillow,matplotlib python ripple_variants.py
    uv run --with numpy,shapely,manifold3d==3.2.1,scipy,pillow,matplotlib python poker_chip.py
    uv run --with numpy,shapely,manifold3d==3.2.1,scipy,pillow,matplotlib python render_chip.py && node render_chip.js

`manifold3d` 4.x dropped `FillRule`, which the models use: pin `manifold3d==3.2.1`.

The saved 3MF settings are the PLA profile from 3d-print-settings: choose PETG and 0.12 mm layers before slicing.

Print the mould master at 0.08 mm layers, then smooth the ripple floor (thin coat of fully cured epoxy or clear sealer) before casting silicone. Test a patch of silicone on the sealed master first: uncured epoxy, some paints and sulfur stop platinum silicone curing.

## Credits

The glyph outlines are traced from "Stargate SG·1 symbol 01.svg" to "39.svg" by SGC.Alex on Wikimedia Commons
(for example https://commons.wikimedia.org/wiki/File:Stargate_SG%C2%B71_symbol_01.svg), licensed CC BY-SA 3.0
(https://creativecommons.org/licenses/by-sa/3.0/). `glyphs_show/` holds Commons' PNG renders of those files.
`glyphs_show.json` and the glyph shapes in the STL and 3MF files are adapted from them and shared under the same licence.
Numbering follows the Commons files, placed clockwise from the top chevron with 01 (point of origin) at the top.
Stargate is a trademark of MGM; this is a personal fan project.
