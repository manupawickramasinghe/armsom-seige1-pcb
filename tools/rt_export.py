# board -> router input (inside KiCad image). coordinates relative to (40,40), mm
import pcbnew,json,sys
OX,OY=.0181,.0402  # grid origin chosen so that the channels between eMMC balls fall on the grid
b=pcbnew.LoadBoard(sys.argv[1]); o=open('/w/rt_in.txt','w')
sh=pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(sh,False)
ol=sh.Outline(0); o.write('E %d '%ol.PointCount()+' '.join('%.5f %.5f'%(ol.CPoint(i).x/1e6-40-OX,ol.CPoint(i).y/1e6-40-OY) for i in range(ol.PointCount()))+'\n')
nets={}; idx=1
def nid(n):
    if n not in nets: nets[n]=len(nets)+1
    return nets[n]
EP={'U2400':'25','U2700':'41','U2800':'49','U2202':'4'}
for f in b.GetFootprints():
    r=f.GetReference()
    for p in f.Pads():
        L=(1 if p.IsOnLayer(pcbnew.F_Cu) else 0)|(8 if p.IsOnLayer(pcbnew.B_Cu) else 0)
        if not L: continue
        th=p.GetAttribute() in(pcbnew.PAD_ATTRIB_PTH,pcbnew.PAD_ATTRIB_NPTH)
        if th: L=15
        ps=pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(ps,pcbnew.F_Cu if L&1 else pcbnew.B_Cu,0,2000,pcbnew.ERROR_OUTSIDE)
        q=ps.Outline(0); n=p.GetNetname(); npth=p.GetAttribute()==pcbnew.PAD_ATTRIB_NPTH
        cl=.5 if r[:3]=='FID' else (.2 if npth else 0)
        o.write(f'P {r} {p.GetNumber() or "-"} {nid(n) if n and not n.startswith("unconnected") else 0} {L} {int(th and not npth)} {int(EP.get(r)==p.GetNumber())} {cl} {q.PointCount()} '+' '.join('%.5f %.5f'%(q.CPoint(i).x/1e6-40-OX,q.CPoint(i).y/1e6-40-OY) for i in range(q.PointCount()))+'\n')
PW=set(json.load(open('/w/pwrnets.json')))
def cls(n):
    if n=='GND': return 'G'
    return 'P' if n in PW else 'S'
for n,i in nets.items(): o.write(f'N {i} {cls(n)} {n.replace(" ","~")}\n')
o.close(); print(len(nets))
