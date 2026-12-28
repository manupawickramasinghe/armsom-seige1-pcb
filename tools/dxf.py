import sys,ezdxf,collections
for f in sys.argv[1:]:
    d=ezdxf.readfile(f); m=d.modelspace(); print(f,d.dxfversion,d.header.get('$INSUNITS'),len(m))
    c=collections.Counter((e.dxf.layer,e.dxftype()) for e in m)
    for k,v in sorted(c.items()): print(k,v)
    from ezdxf import bbox
    print(bbox.extents(m))
