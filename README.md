# Banana Pi M1S / ArmSoM Sige1 reconstruction

An editable KiCad and FreeCAD project of the Banana Pi BPI-M1S (ArmSoM Sige1), rebuilt from what the makers publish.

**This is a reconstruction.** It is not made or approved by ArmSoM or Banana Pi. The circuit, pads, positions and outline come from maker documents. The copper layout is ours. Nothing here has been built or tested, so do not treat it as ready to manufacture.

| Folder | Contents |
|---|---|
| `docs/` | Research notes, inventory, dimensions, datasheets, verification report |
| `reference_images/` | Photographs from the Banana Pi documentation (CC BY-SA) |
| `kicad/` | Open `banana_pi_m1s.kicad_pro` in KiCad 10. Sheets in `schematic/`, libraries in `symbols/`, `footprints/`, `3d_models/` |
| `freecad/` | FreeCAD assembly and exports |
| `manufacturing/` | Gerbers, drill, bill of materials, pick and place |
| `reports/` | Rule checks, validation, screenshots |
| `tools/` | Scripts that produced the files (paths are those of the build machine) |

`STATUS.md` says what is done and what comes next.

Licence: none chosen yet. The schematic redraws ArmSoM's published drawing, whose licence is not stated, so ask ArmSoM before reusing it. The photographs in `reference_images/` are CC BY-SA, by Banana Pi.

The largest file is the 32 MB STEP assembly. Everything is stored in plain Git, so no Git LFS is needed.
