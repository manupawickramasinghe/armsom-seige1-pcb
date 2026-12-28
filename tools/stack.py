import math
def ms(w,h,t,er): # Hammerstein-Jensen style surface microstrip with thickness correction
    we=w+t/math.pi*(1+math.log(2*h/t)); u=we/h; e=(er+1)/2+(er-1)/2/math.sqrt(1+12/u); return (60/math.sqrt(e)*math.log(8/u+u/4) if u<1 else 120*math.pi/math.sqrt(e)/(u+1.393+.667*math.log(u+1.444)))
def sl(w,h1,h2,t,er): return 80/math.sqrt(er)*math.log(1.9*(2*h1+t)/(.8*w+t))*(1-h1/(4*h2))
out=lambda w:ms(w,.0994,.035,4.1); inn=lambda w:sl(w,.13,.9812,.0175,4.35)
dif=lambda z,s,h:2*z*(1-.48*math.exp(-.96*s/h))
R=[(w,out(w),inn(w)) for w in(.1,.12,.15,.2,.25)]
t='''# Stack-up and design rules

**None of this comes from the maker.** ArmSoM and Banana Pi publish no copper files and no stack-up. The maker's page states six layers; everything else below is ours. This is our design choice for the reconstruction. A real board has to be measured to replace it.

## Layers, top to bottom

| Layer | Use | Material | Thickness, mm | Er (assumed) |
|---|---|---|---|---|
| Solder mask | | black | 0.010 | |
| F.Cu | parts, signals, ground fill | copper 1 oz finished | 0.035 | |
| Dielectric 1 | | prepreg | 0.0994 | 4.1 |
| GND1 (In1.Cu) | unbroken ground | copper 0.5 oz | 0.0175 | |
| Dielectric 2 | | core | 0.130 | 4.3 |
| SIG2 (In2.Cu) | signals, power areas | copper 0.5 oz | 0.0175 | |
| Dielectric 3 | | thick filler | 0.9812 | 4.4 |
| PWR (In3.Cu) | power areas, some signals | copper 0.5 oz | 0.0175 | |
| Dielectric 4 | | core | 0.130 | 4.3 |
| GND2 (In4.Cu) | unbroken ground | copper 0.5 oz | 0.0175 | |
| Dielectric 5 | | prepreg | 0.0994 | 4.1 |
| B.Cu | parts, signals, ground fill | copper 1 oz finished | 0.035 | |
| Solder mask | | black | 0.010 | |

Total 1.60 mm. The thickness is an inference: with 1.6 mm our model is 14.64 mm high, and the maker states 14.6 mm.

## Estimated impedance

Closed-form estimates (surface microstrip on the outer layers, offset stripline on SIG2 and PWR), mask not counted. Expect about 10% error; a board maker's solver has to confirm them.

| Track width, mm | Outer layers, ohm | Inner layers, ohm |
|---|---|---|
'''+'\n'.join(f'| {w:.2f} | {a:.0f} | {b:.0f} |' for w,a,b in R)+f'''

Pairs at 0.10 mm track and 0.10 mm gap: about {dif(out(.1),.1,.0994):.0f} ohm outside, about {dif(inn(.1),.1,.13):.0f} ohm inside.

- HDMI, Ethernet and PCIe reference value 100 ohm: close, where the two tracks run together.
- USB 2.0 reference value 90 ohm: about 10% high.
- LPDDR4X: our 0.10 mm tracks are near {out(.1):.0f} ohm, while designs of this kind usually ask for 40 to 50 ohm. Tracks of 0.15 to 0.2 mm would be needed between the chips. **This is not met.**

## Design rules in the project

| Rule | Value | Why |
|---|---|---|
| Smallest gap | 0.09 mm, 0.08 mm inside the eMMC outline | the 0.5 mm ball pitch of the eMMC leaves no more |
| Smallest track | 0.10 mm, 0.08 mm inside the eMMC outline | same |
| Power tracks | 0.25 mm, wider areas poured around them | |
| Vias | 0.30 mm pad, 0.15 mm hole; 0.45 / 0.20 mm for power where there is room | the SoC and memory pitch |
| Copper to board edge | 0.30 mm; 0.10 mm at the RJ45 shells | the maker's own RJ45 pads sit that close to the cut-outs |

A 0.15 mm drilled hole in a 1.6 mm board is a 10.7 to 1 depth ratio. Many board makers refuse that or charge extra for it. Tracks and gaps under 0.09 mm also need a fine-line process.
'''
open('/mnt/project-files/banana-pi-m1s-reconstruction/kicad/pcb/stackup_and_rules.md','w').write(t); print(t[1900:3300])
