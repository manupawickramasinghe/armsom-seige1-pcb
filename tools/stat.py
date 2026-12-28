import sys,pymupdf,collections
d=pymupdf.open(sys.argv[1])
for pn in map(int,sys.argv[2:]):
    p=d[pn-1]; c=collections.Counter(); ex={}
    for g in p.get_drawings():
        k=(g['type'],tuple(round(x,2) for x in g['color'] or ()),tuple(round(x,2) for x in g['fill'] or ()),round(g['width'] or 0,2),''.join(i[0] for i in g['items'])[:12]); c[k]+=1; ex.setdefault(k,(g['rect'],g['items'][:3]))
    print('PAGE',pn)
    for k,v in c.most_common(45): print(v,k,[round(x,1) for x in ex[k][0]])
    t=collections.Counter(); tx={}
    for b in p.get_text('dict')['blocks']:
        for l in b.get('lines',[]):
            for s in l['spans']:
                k=(hex(s['color']),s['font'],round(s['size'],1),l['dir']); t[k]+=1; tx.setdefault(k,[]).append(s['text'])
    for k,v in t.most_common(40): print(v,k,tx[k][:6])
