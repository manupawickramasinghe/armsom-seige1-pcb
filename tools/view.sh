# view.sh name "layer ids" zone_mode image_opacity file
cd /root/w; export DISPLAY=:77
venv/bin/python -I - "$2" $3 $4 <<'P'
import json,sys
f='/root/w/k/banana_pi_m1s.kicad_prl'; d=json.load(open(f)); v=0
for i in sys.argv[1].split(): v|=1<<int(i)
h=f'{v:032x}'; d['board']['visible_layers']='_'.join(h[i:i+8] for i in range(0,32,8)); d['board']['zone_display_mode']=int(sys.argv[2]); d['board']['opacity']['images']=float(sys.argv[3]); d['board']['visible_items']=[x for x in d['board']['visible_items'] if x not in('drc_warnings','drc_errors','footprint_anchors','grid')]
json.dump(d,open(f,'w'),indent=2)
P
scripts/gui.sh run pcbnew /p/${5:-banana_pi_m1s}.kicad_pcb; sleep ${6:-17}; scripts/gui.sh shot $1.png; scripts/gui.sh stop
