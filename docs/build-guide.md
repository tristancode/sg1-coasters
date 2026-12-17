# Stargate coaster set: design, build guide and costing

Exported 5 December 2026 from the project doc (revision 43, written 21 November 2026, last revised for version 4). Images point at the renders in [`previews/`](../previews/).

## Summary

Version 4, 2 December 2026. Each coaster is a 116 mm 3D-printed gate ring, the same size as the 2009 QMx set, painted as a weathered gate with glowing chevrons and carrying the 39 glyphs from the show. The middle is **see-through**: a lightly tinted blue epoxy layer with the ripples on its **top** face, sealed under clear epoxy that sets flat for the mug. The tinted layer is cast inside the ring itself, with the ring upside down on a silicone mould, so it fits the opening exactly and locks into it. The cork backing is a ring under the gate only.

Supplies for 8 cost **A$258.98 (A$32.37 per coaster)** plus delivery on the silicone kit, which I couldn't see. Versions 3 and 4 change no supplies, only how they're used. Add A$29.99 for a heat gun and A$10.40 for pearl powder if you want them.

![Finished coaster preview: painted gate ring with the show glyphs and orange chevrons around a see-through blue centre with ripple rings, over a timber table](../previews/preview_finished.png)

*Preview of the finished coaster on a timber table, rendered from the model with the paint spec colours. The ripples show as deeper and lighter blue rings under the flat clear top.*

| Layer, bottom to top | Height | What it is |
| --- | --- | --- |
| Cork ring | about 2 mm | Self-adhesive cork, 114 mm outside, 88 mm inside; lifts the coaster so light gets under the centre |
| Printed gate ring | 0 to 7.8 mm | PETG, painted, open in the middle, with a locking groove low in the inside wall |
| Tinted layer | 0.3 to about 2.6 mm (13 ml) | Flat underneath, ripples ±0.6 mm on top; cast in the ring, so it fills the opening and the groove exactly |
| Clear epoxy | to 4.6 mm (11 ml) | Fills over the ripples and sets flat and glossy, 1.4 mm below the inner lip |

The gate model and chevrons were drawn for this project. The glyphs are traced from SGC.Alex's show glyph drawings on Wikimedia Commons, used under CC BY-SA 3.0 (credits below). The design follows your development-help rules: parametric source, AUD incl. GST, Australian suppliers, filament at A$20/kg, and one complete test coaster before the run.

## Design

There are two prints: the gate ring (8 of them, plus a test) and one mould master. Both come from sg1\_coaster.py; change a number in its parameter table and re-run it to get new STL and 3MF files.

| Feature | Size | Detail |
| --- | --- | --- |
| Outside | Ø116 mm, 7.8 mm tall | Matches the QMx set. Outer edge bevelled from 6.6 mm down to 1 mm |
| Opening (event horizon) | Ø83 mm, see-through | Takes mugs with a base up to about 80 mm |
| Lock | 0.6 mm groove, 0.8 to 2.0 mm up the inside wall | The tinted layer fills it as it's cast, so it can't push out |
| Inner lip | 1.5 mm wide, 6.0 mm high | Frames the centre, 1.4 mm above the clear surface. It is also the seal while casting: it sits on the mould's flat rim |
| Glyph track | 6.6 mm wide, surface at 5.6 mm | 39 show glyphs at 9.23°, 0.6 mm relief, 39 divider ribs |
| Outer ring | 6.4 mm wide, 6.6 mm high | Two raised bands with a channel of 27 segment blocks, 3 between each pair of chevrons |
| Chevrons | 9 at 40°, top one at 12 o'clock | Housing to 7.2 mm, V frame to 7.8 mm, recessed triangular lens at 7.4 mm |
| Ripples | 5.5 mm wavelength, ±0.6 mm, fading outwards | On the tinted layer's top face, under the clear |
| Mould master | Ø126 mm, about 50 g PETG at 15% infill | A pit with the ripples in its floor, a flat step for the lip, and a deeper step so the gate's glyphs and chevrons never touch the silicone |

![Dimensioned top view and half section of the coaster, with the tinted layer in the ring and clear epoxy above](../previews/drawing_dimensions.png)

![Close-up of the top chevron with the point of origin glyph beneath it](../previews/preview_detail.png)

**How the ripples end up on top, cast in the ring.** A mould only shapes the bottom of a pour, so the ring goes on the mould upside down. The silicone mould has a boss that pushes up into the opening, with the ripples on its end, and a flat rim around it that the inner lip sits on and seals against. The boss is 0.2 mm wider than the opening so it squeezes in snugly. Tinted epoxy poured in through the open back sets against the ripples and fills the groove, and its own surface levels flat to become the see-through underside. Lift the ring off and turn it over, and the ripples are on top, already fitted and locked in. Clear epoxy poured over them gives the mug a flat surface. It's your first approach, with the mould on the other face.

**How the ripples show.** Cured clear epoxy and tinted epoxy bend light almost equally, so once the clear is poured the ripple surface itself nearly disappears. What you see is the colour: the blue is deeper where the disc is thicker under a crest and lighter in the troughs. That is why the ripples are ±0.6 mm (double version 2) and the tinted layer carries all the colour. For more sparkle, dust a little pearl powder over the ripples before the clear goes on, at some cost to see-through.

![Four half sections: the printed master, silicone poured into it, the ring upside down on the mould with tinted epoxy poured into its back, and the ring the right way up with clear epoxy over the ripples](../previews/mould_section.png)

**Glyphs.** All 39 are traced from SGC.Alex's drawings of the show's gate glyphs on Wikimedia Commons, one file per position on the inner ring, kept at their relative sizes (up to 6.4 mm wide) with the top facing outwards. Number 1, the point of origin (the pyramid and sun), sits under the top chevron and the rest run clockwise in the Commons order. I couldn't confirm that order against a screen shot of the prop, so treat it as an assumption; the glyphs themselves are the show's shapes. Strokes come out at about 0.55 to 0.6 mm, which a 0.4 mm nozzle prints at 0.12 mm layers; two tiny holes (in glyphs 22 and 39) may fill in, which the wash hides anyway.

![Sheet of the 39 show glyphs as modelled, numbered 1 to 39](../previews/glyph_sheet.png)

**Files** (in this repo; see the [README](../README.md)): sg1\_coaster.stl and the single and 4-up Bambu 3MF projects for the ring; mould\_master.stl and mould\_master.3mf; cork\_template.svg (two 114/88 mm rings per A4 sheet); holder.stl and holder.3mf for the holder; the source (sg1\_coaster.py, glyph\_import.py with the glyph images, render.py, bambu3mf.py, holder.py, render\_holder.js); volumes.txt; and the previews.

## Colour and paint spec

Cheaper craft acrylics work well here. Citadel paints are thinner and more finely ground, which matters on tiny models, but these coasters are primed and then sealed, and the effects are a wash, a drybrush and an edge highlight, which craft paint does fine. The plan is four FolkArt 59 ml bottles plus a silver, from Officeworks or Spotlight, and you mix the greys yourself. Mix each grey once in a lidded pot and use it for all 8 coasters, so they match.

| Area | Target colour | Paint | How |
| --- | --- | --- | --- |
| Whole ring | Grey primer | Rust-Oleum 2X Flat Grey Primer | 2 light coats from 30 cm |
| Gate base | #4B5153 slate grey | 3 parts Pure Black to 2 parts Vintage White | 2 thin coats, including the inside wall of the opening |
| Recess wash | #1B2022 near black | Pure Black thinned about 1:4 with water and a drop of dishwashing liquid | Over the whole gate, a second coat on the glyph track so it reads darker |
| Drybrush | #8E9699 light grey | 1 part black to 3 parts white | Across the ring so it catches glyphs, dividers, blocks and band edges |
| Glyph tops, sharp edges | #B9BFC0 pale grey | White with a touch of black | Flat of a small brush across glyph tops and chevron V edges. This is what makes the glyphs read |
| Chevrons | Steel sheen | FolkArt Brushed Metallics Silver | Very light drybrush on housings and V frames |
| Lens body | #FF5A14 orange | Vintage White, then 2 coats Pure Orange | White first so the orange stays bright |
| Lens edges and tip | #B8280A deep red | Red with a little orange, thinned | Into the inner tip and along the lens edges |
| Lens glow | #FFB04A hot orange | Orange with a little white | Small stipple in the middle of the lens |
| Gate seal | Satin | Rust-Oleum 2X Satin Clear | 2 light coats. Seal before casting so the epoxy doesn't lift the paint |
| Event horizon | Light azure, see-through | Artko epoxy with Practa transparent blue | Recipe below |

**Disc tint.** All the colour is in the tinted layer, about 2.3 mm thick, and the ripples show as changes in its depth of colour, so tint it more than a thin wash. Per 100 ml of mixed epoxy start with 2 drops of transparent blue and the tip of a toothpick of the green, and test in a cup 2 mm deep over newsprint: the print should still read, but clearly blue. The clear layer stays untinted. Pearl powder makes it cloudy, so leave it out of the mix; a light dusting on the ripples is the better way to add shimmer.

**Airbrush.** Worth using if you already own one, not worth buying for this. It is good for the base coat (an even coat in seconds, with no brush marks over the glyphs) and for a soft red-to-orange gradient on the lenses. Thin FolkArt about 1:1 with airbrush thinner or flow improver. The wash, drybrush and edge highlight still need a brush, and they are what give the gate its look.

## Build guide

Make one complete coaster first and adjust the print, paint and tint on it before doing the other 8. Allow about 10 days end to end, mostly curing. Cure times are typical figures for 1:1 art resin and the Solid Solutions silicone page; use the labels on what you buy.

### 1. Print (Bambu P1S)

- **Ring:** sg1\_coaster\_single.3mf for the test, then sg1\_coaster\_plate\_4.3mf twice. The saved settings are your PLA profile, so choose PETG before slicing. 0.12 mm layers, 3 walls, Arachne, 15% gyroid, 4 top and bottom layers, outer wall about 60 mm/s, no supports.
- **Master:** mould\_master.3mf, PETG or PLA (it never sees heat), 0.08 mm layers so the ripples are smooth, 4 walls, 6 top layers, 15% infill.
- Check the test ring with a phone camera: every glyph separate, lens recessed below the V frame, and the top of the inner lip flat and clean, because it seals against the mould. PETG for the ring because a hot mug sits on it; PLA softens around 60 °C.

### 2. Paint the rings

Clean off strings, wash and dry. Prime, base, wash, drybrush, edge highlight and lenses as in the paint spec, then 2 coats of satin clear. Leave 48 hours before casting.

### 3. Make the silicone mould (once)

1. Lightly sand the ripple floor of the master's pit with 600 wet-and-dry, then brush on a thin coat of mixed epoxy and let it cure at least 48 hours. This hides layer lines; the ripples copy whatever finish the master has.
2. **Test first:** mix a teaspoon of silicone and dab it on the box wall. If it is still sticky after 4 hours, something is stopping it curing (uncured epoxy, some sprays, sulfur clays); give the master more time or another seal.
3. Level the master. Mix 80 ml (40 + 40 ml) of silicone slowly for 2 minutes and pour it in one thin stream into the deepest part of the pit, letting it flow out over the ripples and steps, until it is level with the top of the box.
4. Leave it 12 hours, then peel it out and turn it over: a rippled boss in the middle, a flat rim round it, and a lower outer area. A second mould lets you cast two coasters at a time.

### 4. Cast the tinted layer in the ring

1. Work at 20 to 25 °C on a level surface. Wear gloves. Clean the mould with tape to lift dust.
2. Lay a painted ring upside down on the mould and press it down so the boss slides into the opening and the inner lip sits flat on the rim. Rest a small weight across the ring's back so it stays sealed. The glyphs and chevrons sit over the lower outer area and don't touch anything.
3. Mix 30 ml (15 + 15 ml) of epoxy, enough for 2 coasters, slowly for 3 minutes, and add the tint. Pour about 13 ml into the middle of the opening so it covers the ripples and fills the groove, stopping just below the ring's back edge. Pop bubbles with the heat gun on low or a toothpick.
4. Cover against dust and leave 24 hours. Lift the ring off the mould; the silicone lets go of the epoxy, which stays locked in the ring.

### 5. Pour the clear

1. Turn the ring the right way up on the silicone mat. The ripples are now on top.
2. Mix 25 ml (12.5 + 12.5 ml) of untinted epoxy per 2 coasters. Pour about 11 ml into the centre of each so it flows over the ripples and stops 1.4 mm below the inner lip. Pop bubbles, cover, and leave 24 to 48 hours. Pour within the tinted layer's recoat window, or scuff it lightly first, so the two layers bond.

### 6. Back and finish

1. Print cork\_template.svg at 100% (the check line should measure 100 mm) and cut 8 cork rings, 114 mm outside and 88 mm inside. Two fit on an A4 sheet.
2. Stick one under each ring, clear of the disc, and press under a book for an hour.
3. Leave the epoxy 7 days before hot drinks. Hand wash only, and keep out of direct sun to limit yellowing.

## Holder

An upright display rack for a set of 4 coasters; print two for all 8. Each coaster stands on edge in a curved cradle and leans back 15° (top towards the back) against the fin behind it, and each slot sits 4 mm higher than the one in front so every gate shows over the one in front. Each slot's floor slopes down to the back, so the coaster's foot settles against the back fin. There is a fin in front of the first coaster as well as behind each one, so with the lean none of them can tip forward or fall out. The fins only touch the outer gate band (more than 45 mm from the centre), so the see-through centres stay clear. A short ramp with raised treads leads up to the front gate, and both sides of the plinth carry the Abydos address (glyphs 27, 7, 15, 32, 12, 30 and the point of origin, as dialled in season 1, numbered as the Commons files).

| | Size | Notes |
|---|---|---|
| Holder | about 116 × 101 × 71 mm | Prints flat on its base, no supports |
| Slots | 4 × 12.5 mm, fins 2.4 mm, front and back fins 3.2 mm | Fits a 7.8 mm coaster plus a flat cork backing up to 3.5 mm, with 1.2 mm play |
| With coasters | about 124 mm tall at the front, 136 mm at the back | |

The model (holder.py) checks the fit: it places 4 coasters, each with a 114/88 mm cork ring 3.5 mm thick, in the slots and confirms none of them touches the holder (holder.txt).

![4 coasters in the holder](../previews/holder_with_coasters.png)

![The holder empty: fins, ramp and the address on the side](../previews/holder_empty.png)

![Side view: the coasters lean back between fins and step up towards the back](../previews/holder_side.png)

**Print:** holder.3mf (the saved PLA profile is fine: the holder never gets hot). 0.2 mm layers, 3 walls, 15% gyroid, no supports; roughly 110 to 140 g of filament each (check the slicer's figure); print two for the 8. Paint it with the gates' base coat, wash and drybrush if you want it to match. Put the coasters away dry: a groove along the bottom of the cradle lets any drips run out of the front.

**Stability and ballast.** It stands on its own: with any number of coasters in any slots the centre of mass stays well inside the base (about 78 mm along a 105 mm footprint with all 4), so it won't fall over sitting on a shelf. The one way to tip it is to pull a coaster out forwards from the top: that takes about 200 g of sideways pull. Lift coasters straight up and it's a non-issue. Two pockets underneath at the back take M16 nuts (24 mm across flats, up to 15 mm thick) as optional ballast: they add about 66 g and raise that pull to about 250 g, and they also help it not slide. A dab of glue or hot glue holds them; a cork sheet stuck under the base adds grip too.

**Painting the holder.** Four schemes, all with the same coasters (renders: holder\_paint\_options.png, and one image per scheme):

| Scheme | Body | Fins and ramp | Glyph row | Notes |
|---|---|---|---|---|
| 1. Gate match | Same dark slate base coat, wash and drybrush as the rings | Same, ramp a shade darker | Drybrushed light grey | Reads as part of the gate; uses the paints you already have |
| 2. Gate room | Matte concrete grey | Gunmetal (black + silver, or a metallic gunmetal) | Dark grey or black | The gate sitting in the SGC: stands apart from the rings |
| 3. Black and silver | Print in black filament, no base coat | Black fins, silver ramp | Silver | Least painting: only the ramp and glyphs |
| 4. Black and chevron orange | Print in black filament | Very dark grey | Chevron orange, as on the lenses | Ties to the chevrons; the glyphs pop |

The glyphs stand 0.6 mm proud, so a nearly dry brush dragged lightly across the sides picks them out without masking. Finish with the same satin clear as the rings. Paint the ramp before the body if the colours differ, then cut in along its edge.

![Paint options](../previews/holder_paint_options.png)

**Chosen scheme (11 December 2026, Charlimit): gate grey with dusty copper glyphs.** The body, fins and ramp are painted exactly like the rings, and only the address row on each side is picked out in a muted copper.

| Step | Paint | How |
|---|---|---|
| 1. Prime and base coat | As the rings (dark slate mix) | Whole holder; ramp can take a slightly darker mix |
| 2. Wash | As the rings | Into the slot corners, along the fin roots, the ramp treads and around each glyph |
| 3. Drybrush | As the rings | Fin tops, ramp treads, plinth edges |
| 4. Dusty copper glyphs | Mix 3 parts Pure Orange, 1 part red, a touch of Pure Black (to make it brown), then 1 part of the slate base coat to dust it down | Nearly dry brush dragged lightly across the glyph tops only; two thin passes beat one heavy one |
| 5. Copper glint (optional) | FolkArt Brushed Metallics Silver | The lightest drybrush on the glyph edges: silver over the orange-brown reads as worn copper |
| 6. Seal | Same satin clear as the rings | Whole holder |

Test the mix on a scrap print first: if it reads too bright, add more slate; if too brown, more orange. No new paints are needed.

![Gate grey with dusty copper glyphs](../previews/holder_paint_copper.png)

![Close-up of the copper address row](../previews/holder_paint_copper_glyphs.png)

## Costing

Everything for 8 coasters comes to **A$258.98, or A$32.37 per coaster**, in AUD including GST, from prices on each supplier's site on 21 and 22 November 2026. Click and collect at the Canberra Bunnings, Officeworks and Spotlight costs nothing and the Artko kit ships free. The silicone kit ships from Solid Solutions; its delivery charge only shows at checkout.

| Item | Qty | Price (A$) | Total (A$) | Where |
| --- | --- | --- | --- | --- |
| Artko Artists Epoxy Resin 1 L kit (incl. silicone mat, gloves, pipettes; heat resistant to 80 °C) | 1 | 55.00 | 55.00 | [Bunnings marketplace](https://www.bunnings.com.au/artko-artists-epoxy-resin-1-litre-kit_p1089002) |
| Solid Solutions Silicone Rubber 1:1 Mould Maker 1 L kit (platinum cure, 30A) | 1 | 38.97 | 38.97 + delivery | [Solid Solutions](https://solidsolutions.com.au/products/silicone-rubber-1-1-mould-maker-1l-kit) |
| Practa transparent resin dye 4 × 10 ml | 1 | 8.00 | 8.00 | [Bunnings](https://www.bunnings.com.au/search/products?q=practa%20resin%20dye) |
| Practa 21-piece resin tools kit (cups, sticks, droppers) | 1 | 19.95 | 19.95 | [Bunnings](https://www.bunnings.com.au/practa-21-piece-resin-tools-accessories-kit_p1152177) |
| Rust-Oleum 2X Flat Grey Primer 340 g | 1 | 15.96 | 15.96 | [Bunnings](https://www.bunnings.com.au/rust-oleum-2x-ultra-cover-flat-grey-primer-340g_p1580683) |
| Rust-Oleum 2X Satin Clear 340 g | 1 | 17.98 | 17.98 | [Bunnings](https://www.bunnings.com.au/rust-oleum-2x-ultra-cover-satin-clear-spray-paint-340g_p1580817) |
| FolkArt acrylic 59 ml: Pure Black, Vintage White, Pure Orange, a red | 4 | 6.52 | 26.08 | [Officeworks](https://officeworks.com.au/shop/officeworks/p/folk-art-acrylic-paint-59ml-pure-orange-fa0080180) or Spotlight |
| FolkArt Brushed Metallics Silver | 1 | 5.00 | 5.00 | [Officeworks](https://officeworks.com.au/shop/officeworks/p/folkart-brushed-metallics-acrylic-paint-silver-fa5111), in store |
| Warhammer Colour Dry Brush Medium | 1 | 14.00 | 14.00 | [Games Workshop](https://www.warhammer.com/en-AU/plp?search=drybrush) or a hobby shop |
| Warhammer Colour Layer Brush Small | 1 | 11.00 | 11.00 | [Games Workshop](https://www.warhammer.com/en-AU/plp?search=layer%20brush) |
| Shamrock Naturals Adhesive Cork Sheets A4, 10 pack | 1 | 15.00 | 15.00 | [Spotlight](https://www.spotlightstores.com/en-au/p/shamrock-naturals-adhesive-cork-sheets-10-pack/BP80672400-natural) |
| Sabco nitrile gloves, 100 pack | 1 | 15.75 | 15.75 | [Bunnings](https://www.bunnings.com.au/search/products?q=nitrile%20gloves) |
| Rocket 400/600 wet-and-dry sheets, 6 pack | 1 | 7.29 | 7.29 | [Bunnings](https://www.bunnings.com.au/rocket-400-600-wet-dry-sanding-sheets-6-pack_p0528064) |
| PETG filament: 9 rings at about 39 g, master 58 g, spare | 450 g | 20.00/kg | 9.00 | Costed at A$20/kg per your guide |
| **Total** |  |  | **258.98** | A$32.37 per coaster, plus silicone delivery |
| Optional: Practa Dual Temp Craft Heat Gun | 1 | 29.99 | 29.99 | [Bunnings](https://www.bunnings.com.au/search/products?q=practa%20heat%20gun) |
| Optional: Jacquard Pearl Ex Pearl White 14 g, for a hint of shimmer | 1 | 10.40 | 10.40 | [Officeworks](https://officeworks.com.au/shop/officeworks/p/jacquard-pearl-ex-pigment-14g-pearl-white-rdjac1651) |

What changed from version 1: the Citadel paints and the large brush are out and Pearl Ex is now optional (−A$101.20); FolkArt paints and the silicone are in (+A$70.05). Each coaster uses about 13 ml of tinted and 11 ml of clear epoxy, about 30 ml with waste, so 9 coasters plus sealing the master use about a third of the 1 L kit. Each mould takes about 80 ml of silicone, so the 1 L kit makes several.

Price notes: Officeworks showed A$6.52 for Vintage White and Pure Orange; the Pure Black page showed no price and I didn't find a FolkArt red, so those two are costed at the same A$6.52. Spotlight stocks FolkArt too, but its pages wouldn't load for me to compare. The pink silicone kit was in stock; the translucent one (A$35.97) was out of stock. If you already own brushes, gloves or sandpaper, take those lines off.

## Decisions, assumptions and open questions

| Decision | Why |
| --- | --- |
| Tinted layer cast inside the ring, upside down on a silicone mould, ripples formed on its top face; clear poured flat over it (v4, Charlimit: ripples on top, clear over, mug unaffected, cast with the ring for an exact fit) | A mould only shapes the bottom of a pour, so the ring goes on it upside down. The tinted layer fits and locks in exactly, all 8 match, its underside levels flat for a clean view, and the clear gives the mug a flat top. Version 3's separate disc needed a ledge and had to be fitted and trimmed |
| Ripples ±0.6 mm, all the tint in the disc | Under clear epoxy the ripple surface nearly vanishes optically; the ripples show as deeper and lighter blue where the tinted layer is thicker or thinner |
| Groove low in the inner wall; the lip seals on the mould | The tinted layer fills the groove as it is cast, so it can't push out, instead of relying on epoxy's grip on painted PETG. The lip's flat top on the mould's rim keeps epoxy off the painted gate |
| Show glyphs from SGC.Alex's Commons drawings (v2) | You asked for the show's glyphs; these are traced from the prop, one per position, and the licence allows reuse with credit |
| FolkArt craft acrylics, no airbrush needed (v2) | About A$70 cheaper than Citadel, fine under primer and a sealer coat; an airbrush helps only if you already own one |
| 116 mm, PETG ring | Same size as the QMx set; PETG holds its shape under a hot mug |
| Artko epoxy | Rated heat resistant to 80 °C, 1:1 mix, free delivery through Bunnings |

Assumptions: the Commons file order (01 to 39) is the order round the gate, starting under the top chevron; cork is about 2 mm thick; ±0.6 mm ripples in a 2.3 mm tinted layer give enough colour change to read clearly under the clear (check on the test coaster; raise RIPPLE\_A or the tint if they're faint); the master's sealed surface lets platinum silicone cure (the test patch checks it).

Open questions:

- Do you already have a heat gun, brushes or PETG? Each takes a line off the costing.
- ~~Do you want this kept in its own GitHub repo, as your development-help guide suggests?~~ Done: this repo, created 5 December 2026.

## Sources and credits

- [QMx Stargate SG-1 Coaster Set listing on eBay](https://www.ebay.com/itm/377631363351), for the size and look of the original
- Glyphs: "Stargate SG·1 symbol 01.svg" to "39.svg" by SGC.Alex, [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Stargate_SG%C2%B71_symbol_01.svg), licensed [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). The glyph outlines in the model are adapted from them and shared under the same licence. Stargate is a trademark of MGM; this is a personal fan project.
- Prices: Bunnings, Officeworks, Spotlight, Games Workshop AU and Solid Solutions, checked 21 and 22 November 2026; silicone cure and pot life from the Solid Solutions product page
- Your [development-help](https://github.com/tristancode/development-help) and [3d-print-settings](https://github.com/tristancode/3d-print-settings) repos
