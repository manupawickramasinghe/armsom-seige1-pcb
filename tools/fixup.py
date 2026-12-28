# last touches: same-net vias whose holes are too close, pours that touch nothing, ground islands (inside the KiCad image)
import pcbnew,json,sys,math
p=sys.argv[1]; b=pcbnew.LoadBoard(p); MM=pcbnew.FromMM
V=[t for t in b.GetTracks() if t.Type()==pcbnew.PCB_VIA_T]; V.sort(key=lambda t:(t.GetPosition().x,t.GetPosition().y)); dead=set(); n=0
for i,a in enumerate(V):
    if i in dead: continue
    for j in range(i+1,len(V)):
        c=V[j]; d=c.GetPosition()-a.GetPosition()
        if d.x>MM(.6): break
        if j in dead or a.GetNetCode()!=c.GetNetCode(): continue
        if math.hypot(d.x,d.y)<(a.GetDrill()+c.GetDrill())/2+MM(.2):
            for l in(pcbnew.F_Cu,pcbnew.In2_Cu,pcbnew.In3_Cu,pcbnew.B_Cu):
                t=pcbnew.PCB_TRACK(b); t.SetStart(a.GetPosition()); t.SetEnd(c.GetPosition()); t.SetLayer(l); t.SetWidth(MM(.1)); t.SetNet(a.GetNet()); b.Add(t)
            dead.add(j); n+=1; 
for j in dead: b.Remove(V[j])
D=json.load(open('/w/drc.json')); u={i['uuid'] for v in D['violations'] if v['type']=='isolated_copper' for i in v['items']}; k=0
for z in list(b.Zones()):
    if z.m_Uuid.AsString() in u and z.GetNetname()!='GND': b.Remove(z); k+=1
print('vias merged',n,'dead pours removed',k)
b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(p,b)
# ground islands without any via or plated pad
G=[t.GetPosition() for t in b.GetTracks() if t.Type()==pcbnew.PCB_VIA_T and t.GetNetname()=='GND']
P=[(q.GetPosition(),q) for f in b.GetFootprints() for q in f.Pads() if q.GetNetname()=='GND']
for z in b.Zones():
    if z.GetNetname()!='GND': continue
    for l in z.GetLayerSet().Seq():
        s=z.GetFilledPolysList(l)
        for i in range(s.OutlineCount()):
            o=s.Outline(i); q=pcbnew.SHAPE_POLY_SET(); q.AddOutline(o)
            for h in range(s.HoleCount(i)): q.AddHole(s.Hole(i,h),0)
            hv=any(q.Collide(g,MM(.1)) for g in G); hp=[r for g,r in P if (r.IsOnLayer(l)) and q.Collide(g,MM(.1))]
            if not hv and not any(r.GetDrillSizeX() for r in hp): c=o.BBox().GetCenter(); print('no via:',b.GetLayerName(l),round(o.Area()/1e12,2),'mm2 at',c.x/1e6,c.y/1e6,[r.GetParentFootprint().GetReference()+'.'+r.GetNumber() for r in hp][:4])
