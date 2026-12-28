import pymupdf,json,re,math,collections,ezdxf
from ezdxf.math import bulge_to_arc
d=pymupdf.open('/root/w/src/SMD_V1.1.pdf'); N=json.load(open('/root/w/net12.json')); 
out={}
for i,(side,f) in enumerate((('top','TOP'),('bottom','BOTTOM'))):
    p=d[i]; best=None
    for g in p.get_drawings():
        r=g['rect']
        if r.width>200 and (best is None or r.width>best.width): best=r
    # board outline spans 92 x 62; top edge y=124 at min y in the page
    k=best.width/92; print(side,best,k,best.height/62)
    sgn=1 if side=='top' else -1
    X=lambda x:(x-best.x0)/k if side=='top' else (x-best.x0)/k-92
    Y=lambda y:124-(y-best.y0)/k
    dx=ezdxf.readfile(f'/root/w/src/{f}.dxf').modelspace()
    asm=[];pads=[]
    for e in dx:
        l=e.dxf.layer
        if l.startswith('PG_') or l.startswith('PIN'):
            if e.dxftype()=='CIRCLE': pads.append(dict(k='c',x=e.dxf.center.x,y=e.dxf.center.y,r=e.dxf.radius)); continue
            v=[(q.dxf.location.x,q.dxf.location.y,q.dxf.get('bulge',0)) for q in e.vertices]
            (asm if l.startswith('PG_') else pads).append(dict(k='p',v=v,closed=e.is_closed))
    T=[]
    for b in p.get_text('dict')['blocks']:
        for ln in b['lines']:
            t=''.join(s['text'] for s in ln['spans']).strip()
            r=ln['bbox']
            if re.match(r'^[A-Z]{1,4}\d{3,5}$',t): T.append((t,X((r[0]+r[2])/2),Y((r[1]+r[3])/2),[round(a,3) for a in ln['dir']]))
    out[side]=dict(asm=asm,pads=pads,text=T); print(len(asm),len(pads),len(T),T[:3])
    print(collections.Counter(tuple(t[3]) for t in T))
json.dump(out,open('/root/w/place.json','w'))
