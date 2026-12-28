import json,collections,re
m=json.load(open('/root/w/net12.json')); A=json.load(open('/root/w/attrs.json'))
# NC pins without an X, dirs, label dirs
nx=[]; 
for P in m['pages']:
    ncs=[((s[0][0]+s[1][0])/2,(s[0][1]+s[1][1])/2) for s in P['nc']]
    for g in P['gates']:
        for p in g['pins']:
            net=m['comp'][g['base']][p['num']]['net']
            if net.startswith('unconnected'):
                if not any(abs(x[0]-p['o'][0])<.4 and abs(x[1]-p['o'][1])<.4 for x in ncs): nx.append((P['page'],g['ref'],p['num'],p.get('name')))
print('open pins without X',len(nx),nx[:60])
print(collections.Counter(tuple(l[4]) for l in m['labels']), collections.Counter((l[1]) for l in m['labels']))
pw=collections.Counter(); 
for P in m['pages']:
    for p in P['power']: pw[(p['kind'],p.get('name'),tuple(p['dir']))]+=1
print(pw)
print([ (P['page'],g['ref']) for P in m['pages'] for g in P['gates'] if g['ref']!=g['base']])
