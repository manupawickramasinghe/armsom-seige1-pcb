import sys,pymupdf,re,json,collections,math
PDF=sys.argv[1]; OUT=sys.argv[2]; FIRST=int(sys.argv[3]) if len(sys.argv)>3 else 6
d=pymupdf.open(PDF)
def eq(c,t): return c is not None and all(abs(a-b)<.06 for a,b in zip(c,t))
WIRE=(.5,0,.25);RED=(1,0,0);BLUE=(0,0,1);MAG=(1,0,1)
def R(v): return round(v,2)
pages=[]
for pn in range(FIRST,len(d)+1):
    p=d[pn-1]; dr=p.get_drawings()
    ws=[g['width'] for g in dr if eq(g['color'],WIRE) and g['type']=='s' and g['width']]
    w=collections.Counter(round(x,2) for x in ws).most_common(1)[0][0]
    u={.72:7.2,.48:5.04,.36:3.6}.get(w)
    fr=[]
    for g in dr:
        if eq(g['color'],WIRE):
            for i in g['items']:
                if i[0]=='l':
                    for q in i[1:]:
                        for v in (q.x,q.y): fr.append(v/u-round(v/u))
    fr.sort(); off=fr[len(fr)//2]; best=(max(abs(f-off) for f in fr),u)
    X=lambda v:R(v/u-off)
    P=dict(page=pn,u=u,fit=best[0],wires=[],junc=[],red=[],redc=[],blue=[],text=[],nc=[],w=p.rect.width/u,h=p.rect.height/u)
    for g in dr:
        c=g['color']
        if eq(c,WIRE):
            for i in g['items']:
                if i[0]=='l':
                    a=(X(i[1].x),X(i[1].y));b=(X(i[2].x),X(i[2].y))
                    if a!=b: P['wires'].append([a,b])
        elif eq(c,MAG): r=g['rect']; P['junc'].append((X((r.x0+r.x1)/2),X((r.y0+r.y1)/2)))
        elif eq(c,RED):
            if g['items'][0][0]=='c': r=g['rect']; P['redc'].append((X((r.x0+r.x1)/2),X((r.y0+r.y1)/2),R(r.width/2/u)))
            else:
                for i in g['items']:
                    if i[0]=='l' and g['width']<1.0*u/7.2*1.4:
                        a=(X(i[1].x),X(i[1].y));b=(X(i[2].x),X(i[2].y))
                        if a!=b: P['red'].append([a,b])
        elif eq(c,BLUE):
            its=[]
            for i in g['items']:
                if i[0]=='l':
                    a=(X(i[1].x),X(i[1].y));b=(X(i[2].x),X(i[2].y))
                    if a!=b: its.append(['l',a,b])
                elif i[0]=='re': q=i[1]; its.append(['r',(X(q.x0),X(q.y0)),(X(q.x1),X(q.y1))])
                elif i[0]=='c': its.append(['c']+[(X(q.x),X(q.y)) for q in i[1:]])
                elif i[0]=='qu': its.append(['q']+[(X(q.x),X(q.y)) for q in (i[1].ul,i[1].ur,i[1].lr,i[1].ll)])
            if its: P['blue'].append(dict(items=its,fill=bool(g['fill']),w=R((g['width'] or 0)/u*7.2),dash=g.get('dashes') not in (None,'[] 0')))
        elif c is not None and g['type']=='s':
            for i in g['items']:
                if i[0]=='l' and abs(i[1].x-i[2].x)>.1 and abs(i[1].y-i[2].y)>.1:
                    P['nc'].append([[R(x) for x in c],(X(i[1].x),X(i[1].y)),(X(i[2].x),X(i[2].y))])
    for b in p.get_text('dict')['blocks']:
        for l in b.get('lines',[]):
            for s in l['spans']:
                if not s['text'].strip(): continue
                r=s['bbox']; o=s['origin']
                P['text'].append(dict(t=s['text'].strip(),c=s['color'],b='Bold' in s['font'],f=s['font'][:7],s=R(s['size']/u),d=[round(x) for x in l['dir']],o=(X(o[0]),X(o[1])),r=[X(v) for v in r]))
    # drop exact duplicates
    seen=set();T=[]
    for t in P['text']:
        k=(t['t'],t['o'],t['c'])
        if k not in seen: seen.add(k);T.append(t)
    P['text']=T
    for k in ('wires','junc','red','redc'): 
        s=[];q=set()
        for z in P[k]:
            kk=str(sorted(z)) if k in('wires','red') else str(z)
            if kk not in q: q.add(kk); s.append(z)
        P[k]=s
    pages.append(P); print(pn,u,round(best[0],4),len(P['wires']),len(P['junc']),len(P['red']),len(P['redc']),len(P['blue']),len(P['text']),len(P['nc']))
json.dump(pages,open(OUT,'w'))
