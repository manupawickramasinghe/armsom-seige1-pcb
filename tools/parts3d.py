"""Component models built in FreeCAD from drawing dimensions. Frame: footprint frame, x right, y up, z = 0 on the board surface."""
import FreeCAD as App, Part, json, math
V=App.Vector
F=json.load(open('/root/w/fps.json')); B=json.load(open('/root/w/bodies.json'))
MET=(.66,.66,.68); GOLD=(.85,.68,.25); BLK=(.09,.09,.10); DKG=(.20,.20,.21); CER=(.93,.92,.88); TAN=(.72,.55,.38); WHT=(.93,.91,.84); BRN=(.33,.24,.20); PCBG=(.05,.22,.12)
def box(x0,x1,y0,y1,z0,z1): return Part.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
def cbox(cx,cy,l,w,z0,z1): return box(cx-l/2,cx+l/2,cy-w/2,cy+w/2,z0,z1)
def cyl(x,y,r,z0,z1): return Part.makeCylinder(r,z1-z0,V(x,y,z0))
def topchamf(s,z,d):
    e=[k for k in s.Edges if abs(k.BoundBox.ZMin-z)<1e-6 and abs(k.BoundBox.ZMax-z)<1e-6]
    try: return s.makeChamfer(d,e)
    except Exception: return s
def vfil(s,r):
    e=[k for k in s.Edges if k.BoundBox.XLength<1e-6 and k.BoundBox.YLength<1e-6]
    try: return s.makeFillet(r,e)
    except Exception: return s
def comp(L): return L[0] if len(L)==1 else Part.makeCompound(L)
def gull(p,b,zb,t,w):
    """gull-wing lead from body edge to pad p"""
    x,y=p['x'],p['y']; L,W=b['L'],b['W']; cx,cy=b['cx'],b['cy']; out=[]
    if abs(x-cx)-L/2>abs(y-cy)-W/2:
        s=1 if x>cx else -1; e=cx+s*L/2; tip=x+s*min(p['w']/2-.08,.35); knee=e+s*.18
        a=lambda u,v:(min(u,v),max(u,v)); X=a(e-s*.05,knee+s*t); out=[box(*X,y-w/2,y+w/2,zb,zb+t)]; X=a(knee,knee+s*t); out.append(box(*X,y-w/2,y+w/2,0,zb+t)); X=a(knee,tip); 
        if abs(tip-knee)>t: out.append(box(*X,y-w/2,y+w/2,0,t))
    else:
        s=1 if y>cy else -1; e=cy+s*W/2; tip=y+s*min(p['h']/2-.08,.35); knee=e+s*.18
        a=lambda u,v:(min(u,v),max(u,v)); Y=a(e-s*.05,knee+s*t); out=[box(x-w/2,x+w/2,*Y,zb,zb+t)]; Y=a(knee,knee+s*t); out.append(box(x-w/2,x+w/2,*Y,0,zb+t)); Y=a(knee,tip)
        if abs(tip-knee)>t: out.append(box(x-w/2,x+w/2,*Y,0,t))
    r=out[0]
    for q in out[1:]: r=r.fuse(q)
    return r
def dot(P,b,r,z):
    p=next((q for q in P if q['num'] in('1','A1')),None)
    if not p: return None
    sx=1 if p['x']>=b['cx'] else -1; sy=1 if p['y']>=b['cy'] else -1
    return cyl(b['cx']+sx*(b['L']/2-r*2.2),b['cy']+sy*(b['W']/2-r*2.2),r,z-.02,z)
def build(nm):
    f=F['lib'][nm]; P=f['pads']; b=B[nm]; base=f['base']
    if not b: return []
    L,W,H,cx,cy=b['L'],b['W'],b['H'],b['cx'],b['cy']; z=box; R=[]
    if base[:2] in('R0','C0','C1','L0') or base.startswith('ESD0402'):
        t=L*(.25 if L<1.2 else .2); m=.02*H+.005
        col={'R':(.96,.95,.93),'C':TAN,'L':DKG,'E':BLK}[base[0]]
        R.append(('Body',box(-L/2+t*.6,L/2-t*.6,-W/2+m,W/2-m,m,H-m),col))
        if base[0]=='R': R.append(('Resistive_layer',box(-L/2+t,L/2-t,-W/2+m*2,W/2-m*2,H-m,H-m+.015),BLK))
        R.append(('Terminals',comp([box(-L/2,-L/2+t,-W/2,W/2,0,H),box(L/2-t,L/2,-W/2,W/2,0,H)]),MET)); return R
    if base.startswith(('SOT','TSSOP','SOD','xfmr')):
        zb=.5*H-.08; t=.12 if H<2 else .25; zb=min(zb,1.1)
        lw={'SOT_323':.3,'SOT_23':.4,'SOT_23_5':.4,'SOT_23_6':.4,'SOT-223':.7,'SOD_323':.3,'TSSOP8_3R10X3R10X1R10':.3}.get(base,.4)
        body=topchamf(cbox(cx,cy,L,W,.08 if H<2 else .3,H),H,.1 if H<2 else .4); R.append(('Body',body,BLK))
        R.append(('Leads',comp([gull(p,b,zb,t,3.0 if base=='SOT-223' and p['h']>3 else lw) for p in P]),MET))
        d=dot(P,b,.12 if H<2 else .5,H+.005)
        if d and len(P)>3: R.append(('Pin1_dot',d,(.6,.6,.6)))
        if base=='SOD_323': R.append(('Cathode_bar',box(L/2-.42,L/2-.22,-W/2+.1,W/2-.1,H-.01,H+.005),(.8,.8,.8)))
        return R
    if base.startswith(('QFN','WQFN','VQFN')) or base.startswith('SON10'):
        R.append(('Body',cbox(cx,cy,L,W,.02,H),BLK)); T=[]
        for p in P:
            x0,x1=max(p['x']-p['w']/2,cx-L/2),min(p['x']+p['w']/2,cx+L/2); y0,y1=max(p['y']-p['h']/2,cy-W/2),min(p['y']+p['h']/2,cy+W/2)
            if x1-x0>.03 and y1-y0>.03: T.append(box(x0,x1,y0,y1,0,.2 if p['w']*p['h']<1.2 and not base.startswith('SON') else .03))
        T=[t.common(cbox(cx,cy,L+.002,W+.002,0,.2)) for t in T]
        R.append(('Terminals',comp(T),MET)); d=dot(P,b,.2 if L>2.6 else .12,H+.005)
        if d: R.append(('Pin1_dot',d,(.55,.55,.55)))
        return R
    if base.startswith('BGA'):
        hb=.27; R.append(('Balls',comp([cyl(p['x'],p['y'],.15 if 'BGA401' in base else .14,0,hb) for p in P]),MET))
        R.append(('Substrate',cbox(cx,cy,L,W,hb,hb+.22),PCBG)); m=.25 if 'BGA401' in base else 0; R.append(('Mold',cbox(cx,cy,L-2*m,W-2*m,hb+.22,H),BLK))
        p=next(q for q in P if q['num'] in('A1','A2','A3')); sx=1 if p['x']>=cx else -1; sy=1 if p['y']>=cy else -1; R.append(('Pin1_dot',cyl(cx+sx*(L/2-1),cy+sy*(W/2-1),.3,H-.02,H+.005),(.55,.55,.55))); return R
    if base.startswith('IND'):
        R.append(('Core',topchamf(vfil(cbox(0,0,L,W,.03,H),min(L,W)*.12),H,.08),DKG if L>3 else BRN)); R.append(('Terminals',comp([cbox(p['x']*.82,0,min(p['w'],L*.28),W*.8,0,.06) for p in P]),MET)); return R
    if base.startswith('CM_IND'):
        R.append(('Core',cbox(0,0,L,W,.02,H),BLK)); R.append(('Terminals',comp([cbox(max(-L/2+.1,min(L/2-.1,p['x'])),max(-W/2+.12,min(W/2-.12,p['y'])),.2,.25,0,H*.6) for p in P]),MET)); return R
    if base.startswith('CRY'):
        R.append(('Ceramic_base',cbox(0,0,L,W,0,H*.55),CER)); R.append(('Lid',topchamf(vfil(cbox(0,0,L-.3,W-.3,H*.55,H),.2),H,.05),GOLD if base.startswith('CRY4') else MET)); return R
    if base.startswith('LED'):
        R.append(('Base',cbox(0,0,L,W,0,H*.45),WHT)); R.append(('Lens',cbox(0,0,L*.62,W,H*.45,H),(.85,.95,.85))); R.append(('Terminals',comp([box(-L/2-.005,-L/2+.3,-W/2-.005,W/2+.005,-0.0,H*.4),box(L/2-.3,L/2+.005,-W/2-.005,W/2+.005,0,H*.4)]),GOLD)); return R
    if base=='TS_1088':
        lx=L>W; R.append(('Base',cbox(0,0,L-.3,W-.3,.05,.9),BLK)); c=cbox(0,0,L,W,.7,1.5).cut(cyl(0,0,1.0,.6,1.6)); R.append(('Cover',c,MET)); R.append(('Button',cyl(0,0,.85,.9,2.0),BLK))
        t=[]; 
        for p in P:
            v=(math.copysign(2.4-.4,p['x']),0,.8,1.3) if abs(p['x'])>abs(p['y']) else (0,math.copysign(2.4-.4,p['y']),1.3,.8); t.append(cbox(*v,0,.1))
        R.append(('Terminals',comp(t),MET)); return R
    if base.startswith('ANT'):
        R.append(('Ground_shell',cbox(0,0,1.7,1.7,0,.12),GOLD)); R.append(('Housing',cbox(0,0,2.0,1.3,0,.2),BLK)); R.append(('Ring',cyl(0,0,.75,.12,.6).cut(cyl(0,0,.65,.12,.7)),GOLD)); R.append(('Contact',cyl(0,0,.2,.1,.45),GOLD)); return R
    if base.startswith('MODULE'):
        R.append(('Module_PCB',cbox(0,0,L,W,0,.8),(.08,.25,.15))); R.append(('Shield',topchamf(vfil(cbox(0,0,L-1.2,W-1.2,.8,H),.4),H,.1),MET)); T=[]
        for p in P: T.append(box(max(p['x']-p['w']/2,-L/2-.005),min(p['x']+p['w']/2,L/2+.005),max(p['y']-p['h']/2,-W/2-.005),min(p['y']+p['h']/2,W/2+.005),-0.0,.805))
        R.append(('Edge_pads',comp(T),GOLD)); d=dot(P,dict(b,L=L-1.6,W=W-1.6),.3,H+.005); R.append(('Pin1_dot',d,BLK)); return R
    if base.startswith('SMT_40'):
        bl=[];pi=[];ft=[]
        for i in range(20):
            x=(i-9.5)*2.54; q=cbox(cx+x,cy,2.54,5.08,.0,2.54); q=q.cut(Part.makeCompound([box(cx+x+s*1.27-.35,cx+x+s*1.27+.35,cy+u*2.54-.35,cy+u*2.54+.35,-1,4) for s in(-1,1) for u in(-1,1)])); bl.append(q)
            for s in(-1,1): pi.append(cbox(cx+x,cy+s*1.27,.64,.64,2.54,8.54)); ft.append(box(cx+x-.32,cx+x+.32,min(cy+s*2.4,cy+s*3.75),max(cy+s*2.4,cy+s*3.75),0,.35))
        R+= [('Insulator',comp(bl),BLK),('Pins',comp(pi),GOLD),('Feet',comp(ft),MET)]; return R
    if base.startswith('WF_0R8'):   # housing opens upwards, contacts to +x
        n=len([p for p in P if int(p['num'])<=(3 if '3PLB' in base else 2)]); h=box(cx-L/2,cx+L/2,cy-W/2,cy+W/2,.1,H); cav=box(cx-.7,cx+.7,cy-W/2+.6,cy+W/2-.6,.9,H+.1); R.append(('Housing',h.cut(cav),WHT)); c=[]
        sig=[p for p in P if p['w']<1.4]; big=[p for p in P if p['w']>=1.4]
        dr=1 if sig[0]['x']>cx else -1
        for p in sig: c.append(box(min(cx+dr*(L/2-.1),p['x']+dr*.15),max(cx+dr*(L/2-.1),p['x']+dr*.15),p['y']-.075,p['y']+.075,0,.15)); c.append(cbox(cx-.05,p['y'],.15,.15,.9,2.3))
        R.append(('Contacts',comp(c),MET)); R.append(('Solder_tabs',comp([cbox(p['x']+dr*.2,cy+math.copysign(W/2+.05,p['y']-cy),1.2,.1,0,1.2) for p in big]),MET)); return R
    if base.startswith('USB20A4'):   # opening to +y
        x0,x1,y0,y1=cx-L/2,cx+L/2,cy-W/2,cy+W/2; t=.3; zt=H; zb=zt-5.72
        sh=box(x0,x1,y0,y1,zb,zt).cut(box(x0+t,x1-t,y0+t,y1+1,zb+t,zt-t)); sl=[box(cx+s*3-w/2,cx+s*3+w/2,y1-8.5,y1-2.2,zt-.5,zt+.5) for s in(-1,1) for w in(2.6,)]; tg=[cbox(cx+s*3,y1-5.2,1.6,5.8,zt-.45,zt-.15) for s in(-1,1)]
        R.append(('Shell',sh.cut(Part.makeCompound(sl)).fuse(tg),MET)); R.append(('Insulator',box(x0+t,x1-t,y0+t,y0+4.4,zb+t,zt-t).fuse(box(cx-5.6,cx+5.6,y0+4,y1-1.2,zt-2.6,zt-.95)),WHT))
        R.append(('Contacts',comp([box(p['x']-.5,p['x']+.5,y0+4.4,y1-1.6,zt-2.66,zt-2.55) for p in P if p['num'] in'1234']+[cbox(p['x'],p['y'],.6,.3,-2.7,1.6) for p in P if p['num'] in'1234']),GOLD))
        leg=[]
        for p in P:
            if p['num'] in'56': s=1 if p['x']>cx else -1; leg.append(box(min(cx+s*L/2,p['x']+s*.5),max(cx+s*L/2,p['x']+s*.5)+.0,p['y']-1.0,p['y']+1.0,.3,zb+1.2) if abs(p['x']+s*.5-cx-s*L/2)>.05 else box(p['x']-.2,p['x']+.2,p['y']-1,p['y']+1,.3,2)); leg.append(cbox(p['x'],p['y'],.35,1.7,-3.0,1.0))
        R.append(('Shell_legs',comp(leg),MET)); return R
    if base.startswith('hdmia'):   # opening to +y
        x0,x1,y0,y1=cx-L/2+.5,cx+L/2-.5,cy-W/2,cy+W/2; zt=H; 
        prof=lambda o,y:Part.makePolygon([V(x0+o,y,zt-o),V(x1-o,y,zt-o),V(x1-o,y,zt-3.6),V(x1-1.7-o*.6,y,zt-5.55+o),V(x0+1.7+o*.6,y,zt-5.55+o),V(x0+o,y,zt-3.6),V(x0+o,y,zt-o)])
        o=Part.Face(prof(0,y0+1.2)).extrude(V(0,y1-y0-1.2,0)); i=Part.Face(prof(.3,y0+3)).extrude(V(0,W,0)); wn=[cbox(cx+s*4.2,y1-5.5,1.9,5.0,zt-.6,zt+.2) for s in(-1,1)]; tg=[cbox(cx+s*4.2,y1-5.2,1.1,4.2,zt-.5,zt-.2) for s in(-1,1)]
        R.append(('Shell',o.cut(i).cut(Part.makeCompound(wn)).fuse(tg),MET)); R.append(('Insulator',box(cx-7,cx+7,y0,y0+3.2,.1,3.2).fuse(box(cx-5.4,cx+5.4,y0+3,y1-1.5,zt-3.1,zt-1.9)),BLK))
        R.append(('Contacts',comp([box(p['x']-.09,p['x']+.09,p['y']-1.0,y0+.3,0,.2) for p in P if int(p['num'])<20]),GOLD)); R.append(('Shell_legs',comp([cbox(p['x'],p['y'],.5,p['hole'][1]-.6,-2.2+0,zt-3.8) for p in P if int(p['num'])>=20]),MET)); return R
    if base.startswith('RJ45'):   # opening to +y, sunk into the board cut-out
        x0,x1,y0,y1=cx-L/2,cx+L/2,cy-W/2,cy+W/2; zt=H; zb=zt-11.1; t=.25; yb=y0+3.5
        hous=box(cx-6.9,cx+6.9,yb,y1-.3,zb+.2,zt-t).fuse(box(x0+t,x1-t,y0+.2,y1-.3,.15,zt-t)); cav=box(cx-5.9,cx+5.9,y1-11.5,y1+1,zb+1.4,zb+8.2).fuse(box(cx-3.2,cx+3.2,y1-11.5,y1+1,zb+8.0,zb+10.0)); hous=hous.cut(cav); R.append(('Housing',hous,BLK))
        sh=box(x0,x1,y0,y1,.12,zt).cut(box(x0+t,x1-t,y0+t,y1+1,-1,zt-t)).cut(box(cx-2,cx+2,y1-2.6,y1+1,zt-1,zt+1)); fr=box(x0,x1,y1-t,y1,.12,zt).cut(cav); R.append(('Shell',sh.fuse(fr),MET))
        R.append(('LED_windows',comp([box(cx+s*5.6-1.4,cx+s*5.6+1.4,y1-.4,y1+.02,zt-2,zt-1) for s in(-1,1)]),(.8,.9,.7)))
        R.append(('Contacts',comp([cbox(p['x'],p['y'],.5,.4,-2.6,.3) for p in P if int(p['num'])<=12]+[Part.makeBox(.3,7,.3,V(cx-3.72+i*1.02,y1-11,zb+2.2)) for i in range(8)]),GOLD)); R.append(('Shell_legs',comp([cbox(p['x'],p['y'],.3,1.6,-3.2,1.0) for p in P if int(p['num'])>12]),MET)); return R
    if base.startswith('HYC107'):   # opening to -y
        x0,x1,y0,y1=cx-L/2,cx+L/2,cy-W/2,cy+W/2; zt=H; zc=zt-1.6
        def st(o,y,d):
            r=1.6-o; w=L/2-o; w1=Part.Wire([Part.makeLine(V(cx-w+r,y,zc+r),V(cx+w-r,y,zc+r)),Part.Arc(V(cx+w-r,y,zc+r),V(cx+w,y,zc),V(cx+w-r,y,zc-r)).toShape(),Part.makeLine(V(cx+w-r,y,zc-r),V(cx-w+r,y,zc-r)),Part.Arc(V(cx-w+r,y,zc-r),V(cx-w,y,zc),V(cx-w+r,y,zc+r)).toShape()]); return Part.Face(w1).extrude(V(0,d,0))
        R.append(('Shell',st(0,y0,W).cut(st(.25,y0-1,W-.4)),MET)); R.append(('Tongue',box(cx-3.3,cx+3.3,y0+1.0,y1-1,zc-.35,zc+.35).fuse(st(.3,y1-1.7,1.2)),BLK))
        R.append(('Contacts',comp([box(p['x']-min(p['w'],.3)/2,p['x']+min(p['w'],.3)/2,y1-.3,p['y']+.35,0,.12) for p in P if p['num'][0] in'AB']),GOLD)); R.append(('Shell_legs',comp([cbox(p['x'],p['y'],.25,p['hole'][1]-.35,-1.0,zc) for p in P if p['num'][0]=='H']),MET)); return R
    if base.startswith('TFP09'):
        x0,x1,y0,y1=cx-L/2,cx+L/2,cy-W/2,cy+W/2; notch=cyl(cx-1.2,y0-9.3,11,-1,3)
        s=box(x0,x1,y0,y1,.1,H).cut(box(x0+.2,x1-.2,y0-1,y1-.2,.3,H-.2)).cut(notch); w=[cbox(cx-5+i*1.1,y1-5.0,.6,1.7,H-.4,H+.2) for i in range(8)]; R.append(('Shell',s.cut(Part.makeCompound(w)),MET)); R.append(('Housing',box(x0+.2,x1-.2,y0+4,y1-.2,.3,.7).cut(notch),BLK))
        R.append(('Contacts',comp([cbox(p['x'],p['y'],min(p['w'],.35) if int(p['num'])<9 else p['w']*.8,p['h']*.8,0,.12) for p in P]),MET)); return R
    raise SystemExit('no model '+nm)
