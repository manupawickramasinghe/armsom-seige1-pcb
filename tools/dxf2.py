import sys,ezdxf,collections
d=ezdxf.readfile(sys.argv[1]); m=d.modelspace()
for e in m:
    if e.dxf.layer=='BG_OUTLINE':
        v=[(round(x.dxf.location.x,3),round(x.dxf.location.y,3),round(x.dxf.get('bulge',0),3)) for x in e.vertices]; print(len(v),e.is_closed,v[:60])
c=collections.Counter()
for e in m:
    if e.dxf.layer.startswith('PIN'):
        if e.dxftype()=='CIRCLE': c[('C',round(e.dxf.radius,3))]+=1
        else:
            v=[x.dxf.location for x in e.vertices]; w=max(p.x for p in v)-min(p.x for p in v); h=max(p.y for p in v)-min(p.y for p in v); c[(len(v),round(w,2),round(h,2))]+=1
print(len(c)); print(c.most_common(80))
