# Board dimensions

All values are from the maker DXF files unless noted. Frame of the DXF: millimetres, x to the right, y up, board from y = 62 to y = 124. In KiCad: x + 40, 164 - y.

| Item | Value | Confidence |
|---|---|---|
| Outline | 92.000 x 62.000 mm | verified (DXF, both maker pages) |
| Corner radii | 2.54 mm left, about 1.26 mm right | verified (DXF) |
| Step in the top edge | right of x = 55.205 the edge is at y = 122, left of it at y = 124 | verified (DXF) |
| Cut-outs for the sunk RJ45 sockets | two, 14.0 mm wide, 8.1 mm deep, with rounded ears | verified (DXF and RCH-SP-32 drawing) |
| Mounting holes | (4.00, 67.00), (88.00, 69.40), (88.00, 106.39), (4.00, 106.39) | verified (DXF) |
| Mounting hole size | 2.2 mm hole, 4.0 mm pad | probable (maker footprint name HOLE_2R20_4R00; pad measured 4.01 mm) |
| Fiducials, top | (19.76, 107.72), (85.34, 101.90), (2.67, 71.02) | verified (DXF) |
| Fiducials, bottom | (19.76, 107.72), (88.14, 101.73), (2.67, 71.02) | verified (DXF) |
| Overall height | 14.6 mm | maker page |
| Weight | 38.9 g | maker page |
| Board thickness | 1.6 mm | probable, see research notes; must be measured |
| Layers | 6 | maker page |
| Parts | 253 top, 468 bottom | verified |

The four holes are not on a rectangle: the lower left one sits 2.4 mm lower than the lower right one.

Photo check: a photograph of each side was stretched to fit the hole centres and fiducials. The remaining error at seven marks was 0.05 mm or less, and pads, pin-1 marks and bodies line up. That confirms positions, not heights.
