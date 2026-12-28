import json,collections,re
Q=json.load(open('/root/w/assoc.json')); n=json.load(open('/root/w/num.json')); A=json.load(open('/root/w/attrs.json'))
print(list(n.items())[0])
for s in('top','bottom'):
    P=Q['pads'][s]; print(s,len(P),collections.Counter(p['k'] for p in P))
    print(collections.Counter((len(p['v']) if p.get('v') else 'circ', any(abs(q[2])>1e-6 for q in p['v']) if p.get('v') else 0) for p in P))
used={s:set() for s in('top','bottom')}
for r,v in n.items(): used[v['side']]|={int(i) for i in v['pads']}
for s in used:
    P=Q['pads'][s]; un=[p for i,p in enumerate(P) if i not in used[s]]; print(s,'unused',len(un),collections.Counter((p['k'],round(p['w'],2),round(p['h'],2)) for p in un).most_common(14))
fam=collections.defaultdict(list)
for r,v in n.items():
    if r[0] in 'RC' and r[:3]!='CON' : continue
    fam[(A[r].get('fp',['?'])[0], len(v['pads']))].append(r)
for k,v in sorted(fam.items()): print(k,v[:6],len(v))
