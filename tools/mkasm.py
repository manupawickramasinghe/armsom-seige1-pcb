import sys,os,json,re,math,traceback
sys.path.insert(0,'/root/w/scripts')
import FreeCAD as App, FreeCADGui as Gui, Part, Sketcher, ImportGui, Mesh, MeshPart, parts3d as M
from FreeCAD import Vector as V, Rotation as Ro, Placement as Pl
log=open('/root/w/mkasm.log','w',buffering=1); P=lambda *a:log.write(' '.join(map(str,a))+'\n')
OUT=sys.argv[-1] if sys.argv[-1].startswith('/') and not sys.argv[-1].endswith('.py') else '/root/w/fcout'; os.makedirs(OUT+'/step',exist_ok=True); os.makedirs(OUT+'/stl',exist_ok=True)
T=1.6
def mat(o,c): o.ViewObject.ShapeAppearance=(App.Material(DiffuseColor=c),)
try:
    F=M.F; inv=json.load(open('/root/w/inv.json')); A=json.load(open('/root/w/attrs.json')); As=json.load(open('/root/w/assoc.json')); Nu=json.load(open('/root/w/num.json'))
    d=App.newDocument('banana_pi_m1s'); d.Label='banana_pi_m1s'
    G={n:d.addObject('App::Part',n) for n in('PCB','ICs','Passives','Connectors','Mechanical','Labels')}; LibG=d.addObject('App::DocumentObjectGroup','Part_library')
    # ---- parametric board
    ss=d.addObject('Spreadsheet::Sheet','Board_dimensions')
    for i,(a,b,c,al) in enumerate([('Item','Value','Source',None),('Board thickness','1.6 mm','Probable: 14.6 mm overall height; measure on a real board','board_thickness'),('Mounting hole diameter','2.2 mm','Maker footprint name HOLE_2R20_4R00','hole_d'),('Outline','92 x 62 mm','Maker DXF',None)]):
        ss.set(f'A{i+1}',a); ss.set(f'B{i+1}',('='+b) if al else b); ss.set(f'C{i+1}',c)
        if al: ss.setAlias(f'B{i+1}',al)
    d.recompute()
    O=[(92,120.739,.414),(90.739,122,0),(89.6,122,0),(89.6,115.674,0),(89.673,115.674,-.798),(89.673,113.894,0),(75.474,113.894,-.739),(75.474,115.674,0),(75.6,115.674,0),(75.6,122,0),(71.005,122,0),(71.005,115.674,0),(71.109,115.674,-.76),(71.109,113.894,0),(56.908,113.894,-.803),(56.908,115.674,0),(57.005,115.674,0),(57.005,122,0),(55.205,122,0),(55.205,124,0),(2.54,124,.414),(0,121.46,0),(0,64.54,.414),(2.54,62,0),(89.475,62,0),(90.83,62,.414),(92,63.17,0),(92,64.54,0)]
    sk=d.addObject('Sketcher::SketchObject','Board_outline_sketch'); ns=len(O)
    for i,(x,y,b) in enumerate(O):
        x2,y2,_=O[(i+1)%ns]; a,z=V(x,y-62,0),V(x2,y2-62,0)
        if abs(b)<1e-6: sk.addGeometry(Part.LineSegment(a,z),False)
        else:
            m=V((x+x2)/2+b*(y2-y)/2,(y+y2)/2-62-b*(x2-x)/2,0); sk.addGeometry(Part.Arc(a,m,z),False)
        sk.addConstraint(Sketcher.Constraint('Block',i))
    hs=d.addObject('Sketcher::SketchObject','Mounting_holes_sketch'); HP=[F['place'][r] for r in('H3100','H3101','H3102','H3103')]
    for i,h in enumerate(HP):
        hs.addGeometry(Part.Circle(V(h['x'],h['y']-62,0),V(0,0,1),1.1),False); 
        hs.addConstraint(Sketcher.Constraint('DistanceX',-1,1,i,3,h['x'])); hs.addConstraint(Sketcher.Constraint('DistanceY',-1,1,i,3,h['y']-62)); c=hs.addConstraint(Sketcher.Constraint('Diameter',i,2.2)); hs.setExpression(f'Constraints[{c}]','Board_dimensions.hole_d')
    ex=d.addObject('Part::Extrusion','Board_blank'); ex.Base=sk; ex.DirMode='Normal'; ex.Solid=True; ex.setExpression('LengthFwd','Board_dimensions.board_thickness')
    eh=d.addObject('Part::Extrusion','Hole_cutters'); eh.Base=hs; eh.DirMode='Normal'; eh.Solid=True; eh.setExpression('LengthFwd','Board_dimensions.board_thickness')
    pcb=d.addObject('Part::Cut','PCB_board'); pcb.Base=ex; pcb.Tool=eh
    # plated and unplated holes of the connectors
    cut=[]
    for r,p in F['place'].items():
        for q in F['lib'][p['fp']]['pads']:
            if 'hole' in q and r[0]!='H':
                hw,hh=q['hole']; a=math.radians(p['rot']); s=1 if p['side']=='top' else -1; x=p['x']+s*(q['x']*math.cos(a)-q['y']*math.sin(a)); y=p['y']-62+q['x']*math.sin(a)+q['y']*math.cos(a)
                if p['rot']%180: hw,hh=hh,hw
                rr=min(hw,hh)/2; c=Part.makeCylinder(rr,T+.2,V(x,y,-.1))
                if hw>hh: c=Part.makeBox(hw-hh,hh,T+.2,V(x-(hw-hh)/2,y-hh/2,-.1)).fuse([Part.makeCylinder(rr,T+.2,V(x+u*(hw-hh)/2,y,-.1)) for u in(-1,1)])
                if hh>hw: c=Part.makeBox(hw,hh-hw,T+.2,V(x-hw/2,y-(hh-hw)/2,-.1)).fuse([Part.makeCylinder(rr,T+.2,V(x,y+u*(hh-hw)/2,-.1)) for u in(-1,1)])
                cut.append(c)
    ct=d.addObject('Part::Feature','Connector_hole_cutters'); ct.Shape=Part.makeCompound(cut); fin=d.addObject('Part::Cut','PCB'+'_drilled'); fin.Base=pcb; fin.Tool=ct; d.recompute(); fin.Label='PCB_board_drilled'
    P('board valid',fin.Shape.isValid(),'volume',round(fin.Shape.Volume,1),'bbox',fin.Shape.BoundBox)
    for o in(ex,eh,pcb,ct,sk,hs): o.ViewObject.Visibility=False
    G['PCB'].addObject(fin); mat(fin,(.04,.05,.08)); fin.ViewObject.LineWidth=1
    for side in('top','bottom'):
        L=[]; s=1 if side=='top' else -1
        used=set()
        for r,v in Nu.items():
            if v['side']==side: used|={int(i) for i in v['pads']}
        for i,q in enumerate(As['pads'][side]):
            x,y=s*q['x'],q['y']-62
            if not(0<=x<=92 and 0<=y<=62) or (i not in used and side=='top'): continue
            z=T if side=='top' else -.02
            if q['k']=='c':
                y_=Part.makeCylinder(q['w']/2,.02,V(x,y,z)); L.append(y_.cut(Part.makeCylinder(1.1,.1,V(x,y,z-.04))) if q['w']>3.9 and min(abs(x-h['x'])+abs(y+62-h['y']) for h in HP)<.1 else y_)
            else:
                w=[V(x+s*a,y+b,z) for a,b,_ in q['v']]; 
                try: L.append(Part.Face(Part.makePolygon(w+[w[0]])).extrude(V(0,0,.02)))
                except Exception: pass
        o=d.addObject('Part::Feature',f'Pads_{side}'); o.Shape=Part.makeCompound(L); mat(o,(.80,.80,.78)); setattr(o.ViewObject,'DisplayMode','Shaded'); G['PCB'].addObject(o); P(side,'pads',len(L))
    # ---- part library and instances
    master={}
    for nm in F['lib']:
        R=M.build(nm)
        if not R: continue
        a=d.addObject('App::Part','LIB_'+re.sub(r'\W','_',nm)); a.Label='LIB_'+nm
        for q,s,c in R: f=d.addObject('Part::Feature',q); f.Label=nm+'_'+q; f.Shape=s; mat(f,c); a.addObject(f)
        a.ViewObject.Visibility=False; LibG.addObject(a); master[nm]=a
    n=0; skip=[]
    for r in sorted(F['place'],key=lambda r:(re.match('[A-Z]+',r).group(0),int(re.search(r'\d+',r).group(0)))):
        p=F['place'][r]; pre=re.match('[A-Z]+',r).group(0)
        if p['fp'] not in master: continue
        if A[r]['value'][0] in('NC','DNP') or r=='R3005':
            if r!='J2602': skip.append(r); continue
        fn=re.sub(r'\W+','_',(inv[r]['fn'].split(',')[0] if pre in('U','J','CON','SW') or r in('L2700','L2800') else A[r]['value'][0])).strip('_')
        l=d.addObject('App::Link',f'{r}_{fn}'); l.LinkedObject=master[p['fp']]; l.Label=f'{r}_{fn}'
        l.Placement=Pl(V(p['x'],p['y']-62,T),Ro(V(0,0,1),p['rot'])) if p['side']=='top' else Pl(V(p['x'],p['y']-62,0),Ro(V(0,1,0),180).multiply(Ro(V(0,0,1),p['rot'])))
        g='ICs' if pre in('U','Q','D','TVS') else 'Connectors' if pre in('J','CON') else 'Mechanical' if pre=='SW' else 'Passives'
        l.addProperty('App::PropertyString','Reference','Component'); l.Reference=r; l.addProperty('App::PropertyString','Value','Component'); l.Value=A[r]['value'][0]; l.addProperty('App::PropertyString','Side','Component'); l.Side=p['side']; l.addProperty('App::PropertyString','Confidence','Component'); l.Confidence=inv[r]['conf']
        G[g].addObject(l); l.ViewObject.Visibility=True; n+=1
    P('parts placed',n,'left out as not fitted',len(skip))
    # ---- labels: the board legend, and the chip marks that are readable on photographs
    import Part as _p
    font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    for cand in('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf','/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'):
        if os.path.exists(cand): font=cand; break
    def text(t,x,y,h,rot=0,z=T,bot=False,col=(.95,.95,.95),nm=None):
        W=Part.makeWireString(t,font,h*1.3,0); fs=[]
        for ch in W:
            if not ch: continue
            try: fs.append(Part.makeFace(ch,'Part::FaceMakerBullseye'))
            except Exception as e: pass
        c=Part.makeCompound(fs); b=c.BoundBox; c.translate(V(-(b.XMin+b.XMax)/2,-(b.YMin+b.YMax)/2,0)); c=c.extrude(V(0,0,.02))
        o=d.addObject('Part::Feature',nm or 'Text_'+re.sub(r'\W','_',t)); o.Label=nm or 'Text_'+t; o.Shape=c; o.Placement=Pl(V(x,y-62,z),Ro(V(0,0,1),rot)) if not bot else Pl(V(x,y-62,-z+T),Ro(V(0,1,0),180).multiply(Ro(V(0,0,1),rot))); mat(o,col); setattr(o.ViewObject,'DisplayMode','Shaded'); G['Labels'].addObject(o)
    src=open('/root/w/scripts/build_pcb.py').read(); lab=eval(re.search(r'for t in (\[\(.*?\)\]): text',src,re.S).group(1))
    for t in lab: text(*t[:4],rot=t[4] if len(t)>4 else 0)
    text('MicroSD card',92-58.2,85.1,1.1,90,bot=True); text('-G',90.25,64.6,.9,bot=True); text('-R',86.2,64.6,.9,bot=True)
    p=F['place']['U1000']; text('Rockchip',p['x'],p['y']+3,1.6,z=T+1.251,nm='U1000_mark_maker',col=(.6,.6,.6)); text('RK3528A',p['x']-1,p['y']+.5,1.0,z=T+1.251,nm='U1000_mark_part',col=(.6,.6,.6))
    for r in('L2700','L2800'):
        p=F['place'][r]; text('QG2439S',p['x'],p['y'],1.2,z=T+4.505,bot=True,nm=r+'_mark',col=(.7,.7,.7))
    d.recompute(); v=Gui.ActiveDocument.ActiveView; v.viewIsometric(); v.fitAll(); d.saveAs(OUT+'/banana_pi_m1s.FCStd'); P('saved',os.path.getsize(OUT+'/banana_pi_m1s.FCStd')//1024,'KiB')
    bb=App.BoundBox()
    for g in G.values(): bb.add(Part.getShape(g).BoundBox)
    P('assembly bbox',bb); P('height',round(bb.ZLength,2))
except Exception: P(traceback.format_exc())
P('END'); log.close()
if 'KEEP' not in os.environ: os._exit(0)
