import sys,pymupdf
d=pymupdf.open(sys.argv[1]); p=d[int(sys.argv[2])-1]; u=float(sys.argv[3]); x0,y0,x1,y1=map(float,sys.argv[4:8])
for g in p.get_drawings():
    r=g['rect']
    if r.x0/u>=x0 and r.x1/u<=x1 and r.y0/u>=y0 and r.y1/u<=y1:
        print(g['type'],[round(c,1) for c in g['color'] or ()],[(i[0],)+tuple((round(q.x/u,2),round(q.y/u,2)) if hasattr(q,'x') and not hasattr(q,'x0') else str(q) for q in i[1:]) for i in g['items']][:2])
for b in p.get_text('dict')['blocks']:
    for l in b.get('lines',[]):
        for s in l['spans']:
            r=[v/u for v in s['bbox']]
            if r[0]>=x0 and r[2]<=x1 and r[1]>=y0 and r[3]<=y1: print(repr(s['text']),hex(s['color']),s['font'],round(s['size']/u,3),l['dir'],[round(v,2) for v in r])
