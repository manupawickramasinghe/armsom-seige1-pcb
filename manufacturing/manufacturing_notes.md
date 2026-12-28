# Manufacturing notes

**Do not order boards from these files yet.** The copper layout is our own reconstruction. It passes KiCad's rule check, but it has not been simulated, reviewed by a board maker, built or tested.

## What is here

| Folder | Files |
|---|---|
| `gerbers/` | 6 copper layers, solder mask, paste, silkscreen, outline, and the job file with the layer order |
| `drill/` | Plated and unplated holes (Excellon, mm) and a drill map PDF for each |
| `bom/` | `bom_fitted.csv` (671 parts), `not_fitted.csv` (42 parts), and KiCad's own list of all symbols |
| `pick_and_place/` | Centre, angle and side of each fitted part, in mm |

Zero point of all files: lower left corner of the board outline, top view. Layer order: F_Cu, GND1, SIG2, PWR, GND2, B_Cu.

## Requests for a board maker

- 6 layers, 1.6 mm, black mask, white print, gold (ENIG) finish. Finish and stack-up are our choice; see `../kicad/pcb/stackup_and_rules.md`.
- Smallest track and gap 0.08 mm, only under the eMMC; 0.09 to 0.10 mm elsewhere.
- Smallest hole 0.15 mm with a 0.30 mm pad. That is a 10.7 to 1 depth ratio and a 0.075 mm ring, which many makers refuse. A thinner board, laser vias or a larger pitch of escape vias would be needed for a normal process.
- Vias under the exposed pads and next to balls: fill and cap, or at least cover with mask.
- Impedance control is **not** requested, because the tracks do not meet a target yet.

## Before anyone builds it

1. Replace the assumed stack-up with a board maker's, then resize the memory, USB, HDMI, PCIe and Ethernet tracks to its impedance figures.
2. Finish the length matching of the memory groups (`../reports/validation/routed_lengths.md`).
3. Check heat and voltage drop on VDD_CPU, VDD_LOGIC and the DDR supplies. Nobody has done this.
4. Confirm the parts marked "probable" or "not stated" in `../docs/component_inventory.csv`. Most resistors and capacitors have no published maker or part number.
5. Check J2602, the Bluetooth antenna socket: the schematic says not fitted, the photographed board has it.
