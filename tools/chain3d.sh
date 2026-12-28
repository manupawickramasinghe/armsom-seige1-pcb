export DISPLAY=:77; cd /root/w
timeout 90 scripts/fc.sh freecad /root/w/scripts/mkstep_gui.py >/dev/null 2>&1; cat mkstep.log
timeout 90 scripts/fc.sh freecad /root/w/scripts/mkasm.py >/dev/null 2>&1; tail -3 mkasm.log
timeout 60 scripts/fc.sh freecadcmd /root/w/scripts/val_fc.py >/dev/null 2>&1
