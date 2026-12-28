# Status (2026-12-28)

Done and checked
- Research: inventory (721 parts), notes, dimensions, sources.
- Schematic: 721 parts, 703 nets, same as the maker drawing pin by pin. Rule check: 0 errors, 0 warnings.
- Board: 6 layers, all nets connected, 0 rule errors, 49 explained warnings. Our own layout, not the factory's.
- FreeCAD: assembly with 672 fitted parts, STEP, STL, renders. Matches the KiCad board.
- Factory files: Gerbers, drill, parts lists, pick and place. Not cleared for ordering.
- Verification report: `docs/verification_report.md`.

Known gaps
- Memory length matching and impedance goals are not met. See the verification report.
- Stack-up is assumed.
- KiCad's window closed by itself once while refilling all zones and checking in one step (software graphics on the build machine). The same step passes from the command line.

Not done
- No remote repository. Nothing pushed. Needs the owner's yes and a choice of public or private.
