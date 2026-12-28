import pymupdf,json,re
N=json.load(open('/root/w/net12.json'))['comp']['U1000']
d=pymupdf.open('/root/w/src/ds/RK3528_V1.0.pdf'); ds={}; buf=''
for pg in range(17,22):
    for l in d[pg].get_text().split('\n'):
        l=l.strip()
        if not l or l in('Pin name','Pin#') or 'Rockchip' in l or 'Datasheet' in l or re.fullmatch(r'\d+',l): buf='' if 'Pin' in l else buf; continue
        if re.fullmatch(r'(1[A-Y]|[A-Y]{1,2})\d{1,2}',l) and l in N: ds[l]=buf; buf=''
        else: buf+=l
print(len(ds),len(N),[k for k in N if k not in ds][:20])
norm=lambda s:re.sub(r'[^A-Z0-9]','',s.upper())
bad=[]
for k,b in ds.items():
    toks=[norm(x) for x in re.split(r'[/|]',N[k]['name']) if len(norm(x))>1]; B=[norm(x) for x in b.split('/')]
    if not set(toks)&set(B): bad.append((k,N[k]['name'][:60],b[:60]))
print(len(bad)); print(*bad[:40],sep='\n')
json.dump(ds,open('/root/w/socds.json','w'))
