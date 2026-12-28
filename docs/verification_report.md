# Verification report (2026-12-28)

What was checked, how, and what was not. "Pass" means the check was run on the files in this repository.

## Results

| Check | How | Result |
|---|---|---|
| Schematic against the maker's drawing | Pin by pin comparison of the KiCad netlist with the netlist read from the published schematic V1.2: 721 parts, 2,631 pins, 703 nets | Pass, 0 differences |
| Electrical rule check | KiCad 10.0.9, `reports/erc/erc_report.txt` | Pass, 0 errors, 0 warnings |
| SoC pins | Against the RK3528 datasheet | Pass, 397 of 401 agree; 4 pins could not be read from the datasheet table, none contradicts it |
| Control pins | 31 pins against the public Linux device tree | Pass |
| Pads and positions | Against the maker's placement drawing (DXF): 2,637 pads | Pass, largest error 0.019 mm |
| Parts on photographs | Model outlines drawn over the rectified photographs, `reports/validation/parts_over_photo_*.jpg` | Pass by eye. This found one mistake: the microSD body was drawn 27 mm away from its pads. Fixed |
| Design rule check | KiCad 10.0.9 with the rules in the project, `reports/drc/drc_report.txt` | Pass, 0 errors, 49 warnings (below) |
| Unconnected nets | Same run | Pass, 0 |
| Board against schematic | Same run | Pass, 0 differences |
| KiCad against FreeCAD | Both files opened and compared, `reports/validation/kicad_vs_freecad.md`: outline, thickness, holes, 672 parts, 2,569 pads, sides, height | Pass |
| Overall height | 14.64 mm in the model, 14.6 mm stated by the maker | Pass |
| Parts that touch each other | Bounding boxes of all fitted parts, same side | Pass, none |

## The 49 warnings

- 24: white print runs over a pad. The Gerber export cuts it away there.
- 14: white print of the edge connectors runs past the board edge, because the connectors do.
- 8: white print over white print, mostly the HPOUT, FAN and VRTC words, which sit as close as on the real board.
- 3: posts of the USB-C data socket come through the board next to the microSD socket on the other side. The real board has the same arrangement.

## Goals that are not met

| Goal | State |
|---|---|
| Length matching of the memory | Strobe pairs match within 0.23 mm and clock pairs within 0.59 mm. One of four data groups is within 0.4 mm. The others spread over 2.4, 5.1 and 5.7 mm, and the address groups over 7.8 and 14.4 mm |
| Length matching of the other pairs | 44 of 49 pairs are within 0.25 mm; the largest skew is 0.86 mm, on a USB 2.0 pair |
| Pairs running side by side | 13 of 49 pairs do so over less than half of their length |
| Impedance | Pairs are near 100 ohm by formula. The memory tracks are near 64 ohm, where 40 to 50 ohm is usual. Nothing was confirmed with a field solver |
| Ordinary board process | No. 0.15 mm holes in a 1.6 mm board and 0.08 mm tracks need a special process |

## Not checked at all

Signal and power integrity, voltage drop, heat, radio performance, emissions, solderability, and whether a built board works. Nothing has been built.

## Main assumptions

1. **Copper and stack-up are ours.** The maker publishes neither. Only the layer count (6) is theirs.
2. **Board thickness 1.6 mm** is inferred from the overall height.
3. **Heights of small parts** are standard package sizes, marked "probable" in the inventory.
4. **Schematic V1.2 is the reference.** The photographed board is dated 2428 and is probably V1.1. Small differences are possible. One is known: J2602 is fitted on the photograph and not in the schematic.
5. **All 3D models are our own,** drawn in FreeCAD from maker drawings and package sizes. No maker's 3D file was copied, because none came with a licence that allows it.

## What a real board would settle

Board thickness, track widths, layer order from a cross-section, heights of the connectors, markings on the small parts, and whether the date code 2428 board matches schematic V1.2. The full list is at the end of `research_notes.md`.
