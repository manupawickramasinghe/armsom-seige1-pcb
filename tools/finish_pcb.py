# planes, pours, stack-up (inside the KiCad image)
import pcbnew,json,sys
src,dst=sys.argv[1:3]; b=pcbnew.LoadBoard(src); MM=pcbnew.FromMM
for z in list(b.Zones()): b.Remove(z)
def zone(layer,net,pts,prio,clr=.12,minw=.1,solid=True):
    z=pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(b.FindNet(net)); o=z.Outline(); o.NewOutline()
    for x,y in pts: o.Append(MM(x+40),MM(y+40))
    z.SetAssignedPriority(prio); z.SetLocalClearance(MM(clr)); z.SetMinThickness(MM(minw)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if solid else pcbnew.ZONE_CONNECTION_THERMAL); z.SetThermalReliefGap(MM(.15)); z.SetThermalReliefSpokeWidth(MM(.2)); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); z.SetZoneName(f'{net} {b.GetLayerName(layer)}'); b.Add(z); return z
box=[(.0,.0),(92,.0),(92,62),(.0,62)]
LY=[pcbnew.F_Cu,pcbnew.In2_Cu,pcbnew.In3_Cu,pcbnew.B_Cu]
for l in(pcbnew.In1_Cu,pcbnew.In4_Cu): zone(l,'GND',box,0,.12,.1,False)
for l in LY: zone(l,'GND',box,0,.12,.1,False)
pw=json.load(open('/w/pours.json')); pw.sort(key=lambda o:o[2])
for i,(l,n,a,p) in enumerate(pw): zone(LY[l],n,p,len(pw)-i+1)
b.GetDesignSettings().SetAuxOrigin(pcbnew.VECTOR2I(MM(40),MM(102)))
fit={r['Reference']:r['Fitted'] for r in __import__('csv').DictReader(open('/w/inv.csv'))}
for f in b.GetFootprints():
    if fit.get(f.GetReference())=='no': f.SetDNP(True)
pcbnew.SaveBoard(dst,b)
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones()); pcbnew.SaveBoard(dst,b); print('zones',len(list(b.Zones())))
