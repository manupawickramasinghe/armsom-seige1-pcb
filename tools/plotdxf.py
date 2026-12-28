import sys,ezdxf
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d=ezdxf.readfile(sys.argv[1]); m=d.modelspace()
fig,ax=plt.subplots(figsize=(26,17))
col={'BG':'k','PG':'#aaa','PI':'r'}
for e in m:
    c=col[e.dxf.layer[:2]]
    if e.dxftype()=='CIRCLE': ax.add_patch(plt.Circle((e.dxf.center.x,e.dxf.center.y),e.dxf.radius,fill=False,color=c,lw=.6))
    else:
        v=[(x.dxf.location.x,x.dxf.location.y) for x in e.vertices]
        if e.is_closed: v.append(v[0])
        ax.plot(*zip(*v),c=c,lw=.6)
ax.set_aspect('equal'); plt.tight_layout(); plt.savefig(sys.argv[2],dpi=75)
