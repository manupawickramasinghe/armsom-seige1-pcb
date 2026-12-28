P="$HOME/w/venv/bin/python -I"
$P ~/w/scripts/netlist.py ~/w/g12.json ~/w/n12.json > ~/w/n12.log 2>&1 && $P ~/w/scripts/nets.py ~/w/n12.json ~/w/net12.json > ~/w/net12.log 2>&1
wc -l ~/w/net12.log; head -c 6000 ~/w/net12.log
