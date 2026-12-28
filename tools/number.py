import json,math,collections,re
Q=json.load(open('/root/w/assoc.json')); N=json.load(open('/root/w/net12.json')); A=json.load(open('/root/w/attrs.json')); comp=N['comp']
info,PADS=Q['info'],Q['pads']
BX=lambda s,x:x if s=='top' else -x      # board x from the drawing's x
# through pads: same place in both drawings
def key(s,p): return (round(BX(s,p['x']),1),round(p['y'],1))
bk=collections.defaultdict(list)
for i,p in enumerate(PADS['bottom']): bk[key('bottom',p)].append(i)
def twin(p,s='top'):
    o='bottom' if s=='top' else 'top'
    for i,q in enumerate(PADS[o]):
        if abs(BX(o,q['x'])-BX(s,p['x']))<.05 and abs(q['y']-p['y'])<.05 and abs(q['w']-p['w'])<.05 and abs(q['h']-p['h'])<.05: return i
    return None
# J2100 took J2502's through pads from the bottom drawing: give them back
I=info['J2100']; I['pads']=[k for k in I['pads'] if twin(PADS['bottom'][k],'bottom') is None]
def rot(x,y,k):
    for _ in range(k): x,y=-y,x
    return x,y
def P(r): 
    I=info[r]; return [(k,PADS[I['side']][k]) for k in I['pads']]
def cen(r):
    I=info[r]; b=I['obb']; return ((b[0]+b[2])/2,(b[1]+b[3])/2) if b else (I['tx'],I['ty'])
LET='A B C D E F G H J K L M N P R T U V W Y AA AB'.split()
def grid(r,pos,tol=.06,rots=range(4)):
    """pos: num->(x,y) in the part's own top view; returns the rotations in which every pad finds a ball"""
    ps=P(r); cx=(min(p['x'] for _,p in ps)+max(p['x'] for _,p in ps))/2; cy=(min(p['y'] for _,p in ps)+max(p['y'] for _,p in ps))/2; out=[]
    X=[v[0] for v in pos.values()];Y=[v[1] for v in pos.values()]; mx,my=(min(X)+max(X))/2,(min(Y)+max(Y))/2
    for k in rots:
        m={}; bad=0
        T={n:rot(x-mx,y-my,k) for n,(x,y) in pos.items()}
        for i,p in ps:
            b=min(T,key=lambda n:(T[n][0]+cx-p['x'])**2+(T[n][1]+cy-p['y'])**2); d=math.hypot(T[b][0]+cx-p['x'],T[b][1]+cy-p['y'])
            if d<tol and b not in m.values(): m[i]=b
            else: bad+=1
        out.append((bad,k,m))
    return [(k,m) for bad,k,m in out if bad==0], min(o[0] for o in out)
cand={}
# --- SoC
pos={}
for n in comp['U1000']:
    if n[0]=='1' and len(n)>1 and n[1].isalpha(): m=re.match(r'1([A-R])(\d+)',n); pos[n]=((int(m[2])-8)*.65,-('ABCDEFGHJKLMNPR'.index(m[1])-7)*.65)
    else: m=re.match(r'([A-Z]+)(\d+)',n); pos[n]=((int(m[2])-11.5)*.6,-(LET.index(m[1])-10.5)*.6)
cand['U1000'],b=grid('U1000',pos,.09); print('U1000 fits',[c[0] for c in cand['U1000']],'worst',b)
pos={n:(lambda m:((int(m[2])-1)*.8,-LET.index(m[1])*.65))(re.match(r'([A-Z]+)(\d+)',n)) for n in comp['U3000']}
cand['U3000'],b=grid('U3000',pos); print('U3000 fits',[c[0] for c in cand['U3000']],b)
pos={n:(lambda m:((int(m[2])-1)*.5,-LET.index(m[1])*.5))(re.match(r'([A-Z]+)(\d+)',n)) for n in comp['U2000']}
cand['U2000'],b=grid('U2000',pos); print('U2000 fits',[c[0] for c in cand['U2000']],b)
# --- leaded parts numbered counter-clockwise
def ring(r,nper,start_rots=range(4),ep=None):
    """pads on up to four sides: left (top->bottom), bottom (l->r), right (b->t), top (r->l)"""
    ps=P(r); cx,cy=cen(r); epad=None
    if ep: epad=max(ps,key=lambda q:q[1]['w']*q[1]['h'])[0]; ps=[q for q in ps if q[0]!=epad]
    hx=max(abs(p['x']-cx) for _,p in ps); hy=max(abs(p['y']-cy) for _,p in ps)
    S={'L':[],'B':[],'R':[],'T':[]}
    for i,p in ps:
        dx,dy=p['x']-cx,p['y']-cy
        horiz=p['w']>p['h']
        if len(nper)==4 or horiz is not None:
            if horiz: S['L' if dx<0 else 'R'].append((i,p))
            else: S['B' if dy<0 else 'T'].append((i,p))
    S['L'].sort(key=lambda q:-q[1]['y']);S['R'].sort(key=lambda q:q[1]['y']);S['B'].sort(key=lambda q:q[1]['x']);S['T'].sort(key=lambda q:-q[1]['x'])
    seq=[s for s in 'LBRT' if S[s]]; out=[]
    for k in range(len(seq)):
        o=seq[k:]+seq[:k]; 
        if [len(S[s]) for s in o]!=list(nper): continue
        l=[i for s in o for i,_ in S[s]]; m={i:str(j+1) for j,i in enumerate(l)}
        if ep: m[epad]=str(ep)
        out.append((o[0],m))
    return out
for r in comp:
    f=A[r].get('fp',['?'])[0]
    if f=='SOT_23_5': cand[r]=[(a,{i:n for i,n in m.items()}) for a,m in ring(r,(3,2))]
    elif f=='SOT_23_6': cand[r]=ring(r,(3,3))
    elif f in('SOT_23','SOT_323'):
        ps=P(r); one=max(ps,key=lambda a:min(abs(a[1]['y']-b[1]['y']) for b in ps if b is not a)); 
        # the lone pad is 3; 1 and 2 run counter-clockwise from it
        cx,cy=sum(p['x'] for _,p in ps)/3,sum(p['y'] for _,p in ps)/3; g=lambda p:math.atan2(p['y']-cy,p['x']-cx)
        o=sorted([q for q in ps if q is not one],key=lambda q:(g(q[1])-g(one[1]))%(2*math.pi)); cand[r]=[('u',{one[0]:'3',o[0][0]:'1',o[1][0]:'2'})]
    elif f=='SOT-223':
        ps=P(r); tab=max(ps,key=lambda q:q[1]['w']*q[1]['h']); o=[q for q in ps if q is not tab]
        d=1 if tab[1]['x']<cen(r)[0] else -1   # tab left: pins on the right run bottom -> top
        o.sort(key=lambda q:d*q[1]['y']); m={q[0]:str(k+1) for k,q in enumerate(o)}; m[tab[0]]='4'; cand[r]=[('u',m)]
    elif f.startswith('TSSOP8'): cand[r]=ring(r,(4,4))
    elif r=='U2400': cand[r]=ring(r,(6,6,6,6),ep=25)
    elif r=='U2700': cand[r]=ring(r,(10,)*4,ep=41)
    elif r=='U2800': cand[r]=ring(r,(12,)*4,ep=49)
    elif r=='U3005': cand[r]=ring(r,(11,14,11,14))
    elif f.startswith('CRY4'):
        ps=P(r); cx,cy=cen(r); o=sorted(ps,key=lambda q:(math.atan2(q[1]['y']-cy,q[1]['x']-cx)+math.pi)%(2*math.pi)); cand[r]=[(k,{o[(j+k)%4][0]:str(j+1) for j in range(4)}) for k in range(4)]
        long_=PADS[info[r]['side']]; good=[]
        for k,m in cand[r]:
            inv={v:long_[i] for i,v in m.items()}
            if math.hypot(inv['1']['x']-inv['2']['x'],inv['1']['y']-inv['2']['y'])>math.hypot(inv['2']['x']-inv['3']['x'],inv['2']['y']-inv['3']['y']): good.append((k,m))
        cand[r]=good
    elif f.startswith('CM_IND'):
        ps=P(r); cx,cy=cen(r); o=sorted(ps,key=lambda q:math.atan2(q[1]['y']-cy,q[1]['x']-cx)); cand[r]=[]
        for k in range(4):
            m={o[(j+k)%4][0]:str(j+1) for j in range(4)}; inv={v:PADS[info[r]['side']][i] for i,v in m.items()}
            # a winding joins 1-2 and 4-3 across the long side
            if math.hypot(inv['1']['x']-inv['2']['x'],inv['1']['y']-inv['2']['y'])>math.hypot(inv['1']['x']-inv['4']['x'],inv['1']['y']-inv['4']['y']): cand[r].append((k,m))
    elif f.startswith('SON10'): cand[r]=ring(r,(5,5))
    elif r in('L2700','L2800'): cand[r]=ring(r,(12,12))
    elif f.startswith('WF_0R8'):
        ps=sorted(P(r),key=lambda q:-q[1]['w']*q[1]['h']); tabs,sig=ps[:2],sorted(ps[2:],key=lambda q:q[1]['y']); n=len(sig)
        # maker's drawing, mating side up, signal pads at the back: circuit 1 is at the right-hand end
        cand[r]=[(d,{**{q[0]:str(k+1) for k,q in enumerate(sig[::d])},tabs[0][0]:str(n+1),tabs[1][0]:str(n+2)}) for d in(1,-1)]
    elif r=='CON3100':
        ps=P(r); m=[]
        for d in (1,-1):
            for flip in (0,1):
                rows=sorted({round(p['y'],1) for _,p in ps}); a={}
                for j,row in enumerate(rows):
                    l=sorted([q for q in ps if abs(q[1]['y']-row)<.2],key=lambda q:d*q[1]['x'])
                    for k,q in enumerate(l): a[q[0]]=str(2*k+1+(j^flip))
                m.append(((d,flip),a))
        cand[r]=m
    elif f.startswith('ANT'):
        ps=P(r); sq=[q for q in ps if q[1]['w']<1]; o=[q for q in ps if q[1]['w']>1]; o.sort(key=lambda q:q[1]['y'])
        cand[r]=[]
        for a,b in ((sq[0],sq[1]),(sq[1],sq[0])): cand[r].append((round(a[1]['w'],2),{a[0]:'1',b[0]:'4',o[0][0]:'2',o[1][0]:'3'}))
    elif r in('J2500','J2501'):
        ps=sorted(P(r),key=lambda q:q[1]['x']); s=[q for q in ps if q[1]['w']<2]; b=[q for q in ps if q[1]['w']>2]
        sq=next(q for q in s if q[1]['k']=='p'); d=-1 if sq is s[-1] else 1
        cand[r]=[('square pad = 1',{**{q[0]:str(k+1) for k,q in enumerate(s[::d])},b[0][0]:'5',b[1][0]:'6'})]
    elif r in('J2700','J2800'):
        ps=P(r); sh=sorted([q for q in ps if q[1]['w']>1.5],key=lambda q:q[1]['x']); s=[q for q in ps if q[1]['w']<1.5]
        ys=sorted({round(q[1]['y'],1) for q in s},reverse=True)
        led=sorted([q for q in s if round(q[1]['y'],1)==ys[0]],key=lambda q:q[1]['x']); sig=sorted([q for q in s if round(q[1]['y'],1)!=ys[0]],key=lambda q:q[1]['x'])
        # maker's top view: mating side up, 9 10 1..8 11 12 from left to right
        m={led[0][0]:'9',led[1][0]:'10',led[2][0]:'11',led[3][0]:'12',sh[0][0]:'13',sh[1][0]:'14',**{q[0]:str(k+1) for k,q in enumerate(sig)}}; cand[r]=[('drawing',m)]
    elif r=='J2900':
        ps=P(r); s=sorted([q for q in ps if q[1]['w']<.5],key=lambda q:-q[1]['x']); b=sorted([q for q in ps if q[1]['w']>.5],key=lambda q:(q[1]['y'],q[1]['x']))
        cand[r]=[('drawing',{**{q[0]:str(k+1) for k,q in enumerate(s)},**{q[0]:str(20+k) for k,q in enumerate(b)}}),('mirror',{**{q[0]:str(k+1) for k,q in enumerate(s[::-1])},**{q[0]:str(20+k) for k,q in enumerate(b)}})]
    elif r in('J2200','J2502'):
        ps=P(r); hol=[q for q in ps if q[1]['k']=='c']; sh=sorted([q for q in ps if q[1]['w']>1],key=lambda q:(q[1]['y'],q[1]['x'])); s=sorted([q for q in ps if q not in hol and q not in sh],key=lambda q:q[1]['x'])
        c=cen(r)[0]; rel={i:round(p['x']-c,2) for i,p in s}; print(r,sorted(rel.values()))
        T={'A5':-1.25,'B7':-.75,'A6':-.25,'A7':.25,'B6':.75,'B5':1.75}; W_={-3.2:'A1',-3.05:'B12',-2.4:'A4',-2.25:'B9',2.25:'B4',2.4:'A9',3.05:'B1',3.2:'A12'}
        res=[]
        for d in(1,-1):
            m={}
            for i,x in rel.items():
                for n,v in list(T.items())+[(n,v) for v,n in W_.items()]:
                    if abs(d*x-v)<.06: m[i]=n
            for k,q in enumerate(sh): m[q[0]]='H%d'%(k+1)
            for q in hol: m[q[0]]='NPTH'
            res.append((d,m,len(s)+6-len(m)))
        cand[r]=[(d,m) for d,m,b in res if b==0]
    elif r=='J2100':
        ps=P(r); s=sorted([q for q in ps if abs(q[1]['w']-.8)<.02],key=lambda q:-q[1]['x']); cd=[q for q in ps if abs(q[1]['w']-1)<.02 and abs(q[1]['h']-1)<.02]; g=sorted([q for q in ps if q not in s and q not in cd],key=lambda q:(q[1]['y'],q[1]['x']))
        cand[r]=[('drawing',{**{q[0]:str(k+1) for k,q in enumerate(s)},cd[0][0]:'9',**{q[0]:str(10+k) for k,q in enumerate(g)}})]
    elif r=='U2200':
        ps=P(r); fx=lambda q:(round(q[1]['x']-15.23,2),round(q[1]['y']-79.22,2)); L={(1.92,-.75):'1',(1.92,-.25):'2',(1.92,.25):'3',(1.92,.75):'4',(1.5,1.4):'5',(1.0,1.4):'6',(.5,1.4):'7',(0,1.4):'8',(.25,1.58):'7',(0,.5):'9',(.17,0):'10',(0,-.5):'11',(0,-1.4):'12',(.25,-1.22):'13',(.5,-1.4):'13',(1.0,-1.4):'14',(1.5,-1.4):'15'}
        m={}
        for q in ps:
            f_=fx(q); n=min(L,key=lambda k:abs(k[0]-f_[0])+abs(k[1]-f_[1])); print('   U2200',f_,L[n],round(abs(n[0]-f_[0])+abs(n[1]-f_[1]),2)); m[q[0]]=L[n]
        cand[r]=[('datasheet order',m)]
    elif len(comp[r])==1: cand[r]=[('1',{info[r]['pads'][0]:'1'})]
    elif len(comp[r])==2:
        i,j=info[r]['pads']; ks=sorted(comp[r]); cand.setdefault(r,[('a',{i:ks[0],j:ks[1]}),('b',{i:ks[1],j:ks[0]})])
miss=[r for r in comp if not cand.get(r)]; print('no numbering',miss)
# ---- choose between candidates by total connection length
sel={r:0 for r in comp if cand.get(r) and len(cand[r])==1}
nets=collections.defaultdict(list)
def xy(r,i): p=PADS[info[r]['side']][i]; return BX(info[r]['side'],p['x']),p['y']
def points(skip=None):
    d=collections.defaultdict(list)
    for r,c in sel.items():
        if r==skip: continue
        for i,n in cand[r][c][1].items():
            if n in comp[r]: d[comp[r][n]['net']].append(xy(r,i))
    return d
order=sorted([r for r in comp if r not in sel and cand.get(r)],key=lambda r:-len(comp[r])); rep={}
import itertools
for it in range(3):
    base=points(); ch=0
    for r in order:
        sc=[]
        d=points(r) if len(comp[r])>2 or it==0 else points(r)
        for c,(nm,m) in enumerate(cand[r]):
            t=0
            for i,n in m.items():
                if n not in comp[r]: continue
                net=comp[r][n]['net']
                if net=='GND': continue
                l=d.get(net)
                if l: x,y=xy(r,i); t+=min(math.hypot(x-a,y-b) for a,b in l)
            sc.append((round(t,2),c))
        sc.sort()
        if sel.get(r)!=sc[0][1]: ch+=1
        sel[r]=sc[0][1]; rep[r]=sc
    print('pass',it,'changed',ch)
    if not ch: break
for r in order:
    if len(comp[r])>2: print(r,[(s,cand[r][c][0]) for s,c in rep[r]])
amb=[r for r in order if len(comp[r])==2 and abs(rep[r][0][0]-rep[r][1][0])<.3]; print('2-pin close calls',len(amb),[(r,rep[r]) for r in amb][:20])
out={r:{'side':info[r]['side'],'c':cen(r),'pads':{str(i):n for i,n in cand[r][sel[r]][1].items()},'obb':info[r]['obb'],'t':(info[r]['tx'],info[r]['ty'])} for r in sel}
for r in comp:
    if r not in out: print('NOT DONE',r); continue
    a=set(out[r]['pads'].values())-{'NPTH'}; b=set(comp[r])
    if a!=b: print('pin set differs',r,a^b)
json.dump(out,open('/root/w/num.json','w'))
