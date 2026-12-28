cd /root/w; venv/bin/python -I scripts/gen_sch.py ~/w/k | cut -c1-900
scripts/kc.sh kicad-cli sch export netlist --format kicadxml -o /w/k.xml banana_pi_m1s.kicad_sch 2>&1 | tail -3
venv/bin/python -I scripts/cmpnet.py k.xml | cut -c1-300
scripts/kc.sh kicad-cli sch erc --severity-all --format json -o /w/erc.json banana_pi_m1s.kicad_sch | tail -2
venv/bin/python -I - <<'P' | cut -c1-700
import json,collections
e=json.load(open('/root/w/erc.json')); c=collections.Counter(); ex=collections.defaultdict(list)
for s in e['sheets']:
    for v in s['violations']: c[(v['severity'],v['type'])]+=1; ex[v['type']].append((s['path'].split('/')[-2],[(i['description'],round(i['pos']['x']*100,1),round(i['pos']['y']*100,1)) for i in v['items']][:2]))
print(c)
for k,v in ex.items(): 
    if k!='footprint_link_issues': print(k,v[:7])
P
