# runs inside the KiCad image: exact outline + placement, no copper yet
import pcbnew,json,math,sys,xml.etree.ElementTree as ET
from pcbnew import VECTOR2I,FromMM,PCB_SHAPE,EDA_ANGLE,DEGREES_T
OUT=sys.argv[1]
F=json.load(open('/w/fps.json')); A=json.load(open('/w/attrs.json')); X=ET.parse('/w/k.xml').getroot(); ESC=json.load(open('/w/netesc.json'))
V=lambda x,y:VECTOR2I(FromMM(x+40),FromMM(164-y))
b=pcbnew.CreateEmptyBoard(); b.SetCopperLayerCount(6)
for l,n in((pcbnew.In1_Cu,'GND1'),(pcbnew.In2_Cu,'SIG2'),(pcbnew.In3_Cu,'PWR'),(pcbnew.In4_Cu,'GND2')): b.SetLayerName(l,n)
b.SetLayerName(pcbnew.User_1,'RefPhoto.Top'); b.SetLayerName(pcbnew.User_2,'RefPhoto.Bottom')
en=b.GetEnabledLayers(); [en.addLayer(l) for l in(pcbnew.User_1,pcbnew.User_2)]; b.SetEnabledLayers(en)
b.GetDesignSettings().SetBoardThickness(FromMM(1.6))
net={}; P={}
for n in X.iter('net'):
    ni=pcbnew.NETINFO_ITEM(b,ESC.get(n.get('name'),n.get('name'))); b.Add(ni); net[n.get('name')]=ni
    for q in n.iter('node'): P[(q.get('ref'),q.get('pin'))]=ni
C={c.get('ref'):c for c in X.iter('comp')}
O=[(92,120.739,.414),(90.739,122,0),(89.6,122,0),(89.6,115.674,0),(89.673,115.674,-.798),(89.673,113.894,0),(75.474,113.894,-.739),(75.474,115.674,0),(75.6,115.674,0),(75.6,122,0),(71.005,122,0),(71.005,115.674,0),(71.109,115.674,-.76),(71.109,113.894,0),(56.908,113.894,-.803),(56.908,115.674,0),(57.005,115.674,0),(57.005,122,0),(55.205,122,0),(55.205,124,0),(2.54,124,.414),(0,121.46,0),(0,64.54,.414),(2.54,62,0),(89.475,62,0),(90.83,62,.414),(92,63.17,0),(92,64.54,0)]
pts=[V(x,y) for x,y,_ in O]
for i,(x,y,bu) in enumerate(O):
    p,q=pts[i],pts[(i+1)%len(O)]
    if p==q: continue
    s=PCB_SHAPE(b); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(FromMM(.05))
    if abs(bu)<1e-6: s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(p); s.SetEnd(q)
    else:
        x2,y2,_=O[(i+1)%len(O)]; mx,my=(x+x2)/2,(y+y2)/2; dx,dy=x2-x,y2-y   # middle of the arc: bulge * half chord, to the right of travel for positive bulge
        m=(mx+bu*dy/2,my-bu*dx/2); s.SetShape(pcbnew.SHAPE_T_ARC); s.SetArcGeometry(p,V(*m),q)
    b.Add(s)
lib='/p/footprints/sige1.pretty'; miss=0
for ref,pl in F['place'].items():
    f=pcbnew.FootprintLoad(lib,pl['fp']); f.SetFPID(pcbnew.LIB_ID('sige1',pl['fp'])); b.Add(f)
    f.SetReference(ref); f.SetValue(A[ref]['value'][0]); f.SetPosition(V(pl['x'],pl['y'])); f.SetOrientationDegrees(pl['rot'])
    if pl['side']=='bottom': f.Flip(V(pl['x'],pl['y']),pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    c=C[ref]; f.SetPath(pcbnew.KIID_PATH(c.find('sheetpath').get('tstamps')+c.find('tstamps').text.split()[0])); f.SetSheetname(c.find('sheetpath').get('names')); 
    sf=[p.get('value') for p in c.iter('property') if p.get('name')=='Sheetfile']; f.SetSheetfile(sf[0] if sf else '')
    for p in c.iter('field'):
        if p.get('name') not in('Footprint','Datasheet','Description') : f.SetField(p.get('name'),p.text or ''); 
    for fl in f.GetFields():
        if fl.GetName() not in('Reference',): fl.SetVisible(False)
        if fl.GetName()=='Datasheet': fl.SetText(next((q.text or '' for q in c.iter('field') if q.get('name')=='Datasheet'),''))
        if fl.GetName()=='Description': fl.SetText(next((q.text or '' for q in c.iter('field') if q.get('name')=='Description'),''))
    dn=A[ref]['value'][0] in('NC','DNP') or ref=='R3005'; f.SetDNP(dn)
    if ref[0]=='H' or (ref[0]=='T' and ref[:3]!='TVS'): f.SetExcludedFromBOM(True)
    for pad in f.Pads():
        k=(ref,pad.GetNumber())
        if k in P: pad.SetNet(P[k])
        elif pad.GetNumber(): miss+=1; print('no net',k)
def text(t,x,y,h,rot=0,bot=False):
    q=pcbnew.PCB_TEXT(b); q.SetText(t); q.SetLayer(pcbnew.B_SilkS if bot else pcbnew.F_SilkS); q.SetPosition(V(x,y)); q.SetTextSize(VECTOR2I(FromMM(h),FromMM(h))); q.SetTextThickness(FromMM(max(.1,h*.13))); q.SetTextAngle(EDA_ANGLE(rot,DEGREES_T)); q.SetMirrored(bot); b.Add(q)
for t in [('USB2.0',17.5,119.75,1.1,90),('USB2.0',33.75,120.7,1.1,90),('HDMI_OUT',35.75,119.1,1.0,90),('RJ45_1000M',54.0,116.0,.9,90),('RJ45_2.5G',73.3,111.9,.9,90),('MASKROM',88.0,103.9,.8),('RESET',89.6,88.0,.9),('WIFI1',89.6,82.8,.9),('WIFI0',89.6,76.75,.9),('BT',90.2,71.8,.9),('ArmSoM-Sige1',60.3,97.5,1.3),('RECONSTRUCTION',58.9,102.4,.9),('NOT FACTORY DATA',58.9,100.8,.9),('DCIN',6.75,66.6,1.1,90),('TYPEC',18.4,66.0,1.1,90),('HPOUT',5.75,87.9,.8,90),('FAN',5.75,81.2,.8,90),('VRTC',5.75,75.7,.8,90),('39',31.4,70.4,.9),('40',31.4,63.5,.9),('2',84.6,63.6,.9),('P',39.1,85.0,.9),('A',45.6,85.0,.9),('1',49.6,82.0,.9),('14',50.0,74.8,.9)]: text(*t)
text('MicroSD card',92-58.2,85.1,1.1,90,True); text('-G',92-1.75,64.6,.9,0,True); text('-R',92-5.8,64.6,.9,0,True)
for side,L in(('top',[(19.76,107.72),(85.34,101.9),(2.67,71.02)]),('bottom',[(19.76,107.72),(88.14,101.73),(2.67,71.02)])):
    for i,(x,y) in enumerate(L):
        f=pcbnew.FootprintLoad('/p/footprints/sige1.pretty','Fiducial_1mm'); f.SetReference(f'FID{i+1+(3 if side=="bottom" else 0)}'); f.SetFPID(pcbnew.LIB_ID('sige1','Fiducial_1mm')); f.SetPosition(V(x,y))
        b.Add(f)
        if side=='bottom': f.Flip(V(x,y),pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
pcbnew.SaveBoard(OUT,b); print('footprints',len(b.GetFootprints()),'nets',b.GetNetCount(),'pads without net',miss)
# position check against the maker pads
Q=json.load(open('/w/assoc.json')); N=json.load(open('/w/num.json')); worst=0; cnt=0
for ref,v in N.items():
    if ref=='R0': continue
    f=b.FindFootprintByReference(ref); mp={}
    for pad in f.Pads(): mp.setdefault(pad.GetNumber() or 'NPTH',[]).append(pad)
    s=1 if v['side']=='top' else -1
    for i,num in v['pads'].items():
        q=Q['pads'][v['side']][int(i)]; bb=q; t=V(s*q['x'],q['y']); pad=min(mp[num],key=lambda p:(p.GetPosition()-t).EuclideanNorm()); bx=pad.GetBoundingBox().GetCenter()
        d=(pad.GetPosition()-t).EuclideanNorm()/1e6 if q['k']=='c' or pad.GetShape()==pcbnew.PAD_SHAPE_CUSTOM else math.hypot(bx.x-t.x,bx.y-t.y)/1e6; worst=max(worst,d); cnt+=1
        if d>.06: print('off',ref,num,round(d,3))
print('pads checked',cnt,'largest position error mm',round(worst,4))
