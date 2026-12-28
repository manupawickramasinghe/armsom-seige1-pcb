# Research notes

Board: Banana Pi BPI-M1S, also sold as BPI-M1 Super and ArmSoM Sige1. The two names are one board: Banana Pi publishes the ArmSoM files under the file name `BPI-M1S_ArmSoM-Sige1`, with the same file sizes, and the silkscreen on the photographed boards says ArmSoM-Sige1.

## What the makers published

| Item | What it is | Used for |
|---|---|---|
| Schematic V1.2 (2024-07-27), 26 pages | Vector PDF with every part, pin and net | All electrical data |
| Schematic V1.1 (week 2428), 22 pages | Same circuit, made with another PDF tool | Cross-check |
| Placement drawing V1.1, 2 pages | Reference names at 1:1 scale, both sides | Which part sits where |
| TOP.dxf and BOTTOM.dxf | Exact pads, outline, cut-outs, holes, part outlines | Footprints, positions, outline |
| Connector drawings and some STEP models | Shared by several Sige boards | Connector sizes |
| RK3528, RTL8211F, BW3752-50B1 datasheets | PDF | Pin check, package sizes |

**Not published, as far as I found:** the PCB layout file, Gerbers, stack-up, drill table, controlled-impedance notes, bill of materials with makers for the small parts. I looked in both makers' public folders, both documentation sites, and web search on 2026-12-28.

## What this means for "1:1"

- **Can match the original:** parts, values, connections, pad shapes, part positions, rotation, board outline, holes.
- **Can only be a reconstruction:** copper tracks, vias, inner layers, stack-up. The photographs show some outer-layer tracks, but not enough to copy them, and the inner four layers are not visible. The layout here is ours and is labelled as reconstructed everywhere.

## How the circuit was read

The PDF drawing is vector, so wires, junction dots, pin lines and text were read as geometry, not by eye or by OCR. A net is formed only where the drawing joins wires: at an end, at a junction dot, at a power symbol, or by an off-page name. Crossing wires with no dot stay separate.

| Check | Result |
|---|---|
| Parts in schematic against placement drawing | 721 and 721, same names |
| V1.2 against V1.1, read from two different PDFs | 703 nets, all identical |
| SoC ball names against the RK3528 datasheet pin list | 397 of 401 agree. The other 4 (A1, A2, 1B7, 1B8) are missing from the datasheet list I could read, so they rest on the schematic alone. No contradiction found |
| Board control pins against the Linux board file `rk3528-armsom-sige1.dts` | All 31 pins compared agree (LEDs, USB power, SD power and voltage, Wi-Fi and Bluetooth enables and wake lines, clock interrupt, PHY reset, PWM supplies, console UART, Bluetooth UART, SDIO) |
| 40-pin header against the Banana Pi pin table | Pin 1 position confirmed by the silkscreen in photos |
| Pin 1 of chips and connectors against photos | Every visible pin-1 mark agrees with the pad numbering used here |

## Revisions

- V1.0 2024-01-19, V1.1 2024-07-01, V1.2 2024-07-26 (dates in the drawing).
- V1.2 changed the USB power switches U2500 to U2502 to SGM2576YN5G/TR and a few resistor values. The connections are the same.
- The boards in the photographs carry the code 2428, which matches V1.1.

## Where the sources disagree

| Topic | Source A | Source B | What I did |
|---|---|---|---|
| Wi-Fi chip | Banana Pi page: RTL8852BS | Schematic: AP6275S or BW3752-50B1. Review board: BW3752-50B1 | Followed the schematic |
| Clock chip | Pages and Linux: HYM8563 | Schematic: LK8563S | Followed the schematic. The two are pin compatible in this circuit |
| Input voltage | ArmSoM page: 4.5 to 18 V | Banana Pi page: USB-C 9, 12 or 15 V, 2 A | Recorded both |
| Memory brand | Review text: EXMT | Logo and part number CXDB4CBAM: CXMT | Recorded as CXMT, probable |
| Antenna socket J2602 | Schematic: not fitted | Photo: fitted | Kept the schematic value and noted it |
| R3005 | Value 0R with a green DNP over it | R3013 next to it is fitted | Treated as not fitted |
| Board thickness | DXF header: 1.098 mm | Overall height 14.6 mm fits 1.6 mm (8.54 header + 1.6 board + 4.5 transformer = 14.64) | Used 1.6 mm, probable, to be measured |

## Assumptions

1. U2400 (USB hub) pin numbers: the drawing prints only 1, 7, 13 and 19. The others follow the normal counter-clockwise order, with the exposed pad as 25.
2. Two-pin parts with no printed numbers were numbered 1 and 2 by position. This does not affect the circuit.
3. The makers' remote-sense ports for VDD_LOGIC and VDD_ARM put both ends of R2301 and R2303 on the same net name. It is drawn that way and kept that way.
4. USB-C shell slots (0.6 mm wide) are an assumption: pad size less a 0.25 mm ring.

## Questions only a real board can settle

Measure or photograph, in one go:
1. Board thickness with calipers, away from the solder mask edge.
2. Straight-on photos of both sides, 12 MP or more, plus one of each short edge.
3. Close-ups of the markings on the memory, eMMC, wireless module, crystals and the small power chips.
4. Is the clock chip marked LK8563S or HYM8563? Which revision is on the silkscreen (2428 or other)?
5. Diameter of the four mounting holes.
6. USB-C sockets: body width, depth, height and how far they stick out past the edge.
7. Height of the tallest part on each side.
