import json
A=json.load(open('/root/w/net11.json'));B=json.load(open('/root/w/net12.json'))
print(set(A['comp'])^set(B['comp']))
f=lambda G:{frozenset(map(tuple,v)) for v in G['nets'].values()}
a,b=f(A),f(B); print(len(a),len(b),len(a&b)); 
for x in list(a-b)[:25]: print('only 1.1',sorted(x)[:6],len(x))
for x in list(b-a)[:25]: print('only 1.2',sorted(x)[:6],len(x))
na={frozenset(map(tuple,v)):k for k,v in A['nets'].items()};nb={frozenset(map(tuple,v)):k for k,v in B['nets'].items()}
for k in na:
    if k in nb and na[k]!=nb[k]: print('name',na[k],nb[k])
