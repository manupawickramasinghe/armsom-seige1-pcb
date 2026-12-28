import json
Q=json.load(open('/root/w/assoc.json')); n=json.load(open('/root/w/num.json'))
B=[(i,p) for i,p in enumerate(Q['pads']['bottom'])]; used={int(i) for r,v in n.items() if v['side']=='bottom' for i in v['pads']}
free=[(i,p) for i,p in B if i not in used]
for r in('J2200','J2500','J2700','J2900','H3100','T1201','T2700'):
    v=n[r]
    for i,num in v['pads'].items():
        p=Q['pads'][v['side']][int(i)]
        if v['side']=='top': m=[(j,round(-q['x'],2),round(q['y'],2),q['k'],round(q['w'],2),round(q['h'],2),len(q.get('v')or[])) for j,q in free if abs(-q['x']-p['x'])<1.3 and abs(q['y']-p['y'])<1.3]
        else: m='bot'
        if m: print(r,num,p['k'],round(p['x'],2),round(p['y'],2),round(p['w'],2),round(p['h'],2),len(p.get('v')or[]),'|',m)
print([ (round(-q['x'],2),round(q['y'],2),round(q['w'],2)) for j,q in free if q['k']=='c' and q['w']>2 and q['w']<2.1])
i=[q for j,q in free if abs(q['w']-1.12)<.01][:2]; print([[ [round(a,3) for a in x] for x in q['v']] for q in i])
