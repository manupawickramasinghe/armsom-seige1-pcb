#!/bin/bash
# manufacturing files from the finished board; output in /root/w/fab
cd /root/w; rm -rf fab; mkdir -p fab/{gerbers,drill,bom,pick_and_place}; B=/p/banana_pi_m1s.kicad_pcb; S=/p/banana_pi_m1s.kicad_sch
K="scripts/kc.sh kicad-cli"
$K pcb export gerbers $B -o /w/fab/gerbers/ --board-plot-params -l F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts --subtract-soldermask --no-protel-ext --use-drill-file-origin 2>&1 | tail -1 &
$K pcb export drill $B -o /w/fab/drill/ --format excellon --excellon-units mm --excellon-separate-th --generate-map --map-format pdf --drill-origin plot 2>&1 | tail -1 &
$K pcb export pos $B -o /w/fab/pick_and_place/pick_and_place_all.csv --format csv --units mm --side both --use-drill-file-origin --exclude-dnp 2>&1 | tail -1 &
$K sch export bom $S -o /w/fab/bom/kicad_bom_all_symbols.csv --fields "Reference,Value,Footprint,\${QUANTITY},\${DNP}" --labels "Reference,Value,Footprint,Qty,DNP" --group-by Value,Footprint 2>&1 | tail -1 &
wait; ls fab/*
venv/bin/python -I scripts/bom.py
