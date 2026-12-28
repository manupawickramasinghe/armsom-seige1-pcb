cd /root/w; B=${1:-banana_pi_m1s.kicad_pcb}; scripts/kc.sh kicad-cli pcb drc --severity-all --schematic-parity --format json -o /w/drc.json $B 2>&1 | tail -3
venv/bin/python -I - <<'P' | cut -c1-420
import json,collections
e=json.load(open('/root/w/drc.json'))
for k in('violations','unconnected_items','schematic_parity'):
    c=collections.Counter((v['severity'],v['type']) for v in e.get(k,[])); print(k,len(e.get(k,[])),dict(c))
    seen=set()
    for v in e.get(k,[]):
        if v['type'] in seen: continue
        seen.add(v['type']); print('   ',v['type'],v['description'][:120],[(i['description'][:70],i.get('pos')) for i in v['items']][:2])
P
