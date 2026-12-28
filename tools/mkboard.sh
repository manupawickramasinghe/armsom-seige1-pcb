#!/bin/bash
# mkboard.sh <router state> : placement + copper + planes + checks
cd /root/w; set -e
scripts/kc.sh python3 /w/scripts/build_pcb.py /p/base.kicad_pcb 2>&1 | tail -1
venv/bin/python -I scripts/inject.py k/base.kicad_pcb /root/w
cp $1 rt_use.txt; venv/bin/python -I scripts/pours.py rt_use.txt
scripts/kc.sh python3 /w/scripts/rt_import.py /p/base.kicad_pcb /p/r1.kicad_pcb 2>&1 | tail -1
scripts/kc.sh python3 /w/scripts/finish_pcb.py /p/r1.kicad_pcb /p/banana_pi_m1s.kicad_pcb 2>&1 | tail -1
rm -f k/r1.kicad_pcb k/r2.kicad_pcb k/t.kicad_pcb k/fp-info-cache; ls -la k/*.kicad_pcb | awk '{print $5,$9}'
venv/bin/python -I scripts/pro.py /root/w/k
