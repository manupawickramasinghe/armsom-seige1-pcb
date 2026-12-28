"""Turn the extracted primitives into components, pins and nets."""
import sys,json,re,collections,math
IN,OUT=sys.argv[1:3]
def q(p): return (round(p[0],1),round(p[1],1))
def onseg(p,a,b,t=.06):
    (x,y),(x1,y1),(x2,y2)=p,a,b
    if min(x1,x2)-t<=x<=max(x1,x2)+t and min(y1,y2)-t<=y<=max(y1,y2)+t:
        L=math.hypot(x2-x1,y2-y1); return abs((x2-x1)*(y1-y)-(x1-x)*(y2-y1))/L<t
    return False
class UF(dict):
    def f(s,a):
        s.setdefault(a,a)
        while s[a]!=a: s[a]=s[s[a]]; a=s[a]
        return a
    def u(s,a,b): s[s.f(a)]=s.f(b)
def segd(p,a,b):
    L=(b[0]-a[0])**2+(b[1]-a[1])**2
    t=0 if L==0 else max(0,min(1,((p[0]-a[0])*(b[0]-a[0])+(p[1]-a[1])*(b[1]-a[1]))/L))
    return math.hypot(p[0]-a[0]-t*(b[0]-a[0]),p[1]-a[1]-t*(b[1]-a[1]))
REF=re.compile(r'^(TVS|CON|LED|FB|SW|[A-Z])\d{3,4}[A-Z]?$')
warn=[]; allp=[]
for P in json.load(open(IN)):
    pn=P['page']; W=[(q(a),q(b)) for a,b in P['wires']]; J=[q(j) for j in P['junc']]
    red=[tuple(sorted((q(a),q(b)))) for a,b in P['red']]; red=list(dict.fromkeys(red))
    H=lambda s:s[0][1]==s[1][1]; V=lambda s:s[0][0]==s[1][0]; Ln=lambda s:round(math.hypot(s[0][0]-s[1][0],s[0][1]-s[1][1]),1)
    used=set(); RS=set(red); power=[]
    # ---- ground symbols: four parallel bars 2.0 / 1.4 / 0.8 / 0.2, spaced 0.3
    for s in red:
        if Ln(s)==2.0 and (H(s) or V(s)):
            cx,cy=(s[0][0]+s[1][0])/2,(s[0][1]+s[1][1])/2
            for dx,dy in ((0,1),(0,-1),(1,0),(-1,0)):
                if (dx==0)!=H(s): continue
                ok=[]
                for k,h in ((1,.7),(2,.4),(3,.1)):
                    c=(cx+dx*.3*k,cy+dy*.3*k)
                    t=tuple(sorted((q((c[0]-h*(dy!=0),c[1]-h*(dx!=0))),q((c[0]+h*(dy!=0),c[1]+h*(dx!=0))))))
                    if t in RS: ok.append(t)
                if len(ok)==3: power.append(dict(kind='GND',at=q((cx,cy)),dir=(dx,dy),name='GND')); used.add(s); used.update(ok)
    # ---- power circles
    for c in P['redc']:
        c0=(c[0],c[1]); best=None
        for s in red:
            if s in used or Ln(s)>1.01: continue
            for a,b in (s,s[::-1]):
                if abs(math.hypot(a[0]-c0[0],a[1]-c0[1])-c[2])<.12 and math.hypot(b[0]-c0[0],b[1]-c0[1])>c[2]+.2: best=(a,b,s)
        if best: power.append(dict(kind='PWR',at=best[1],c=(round(c0[0],2),round(c0[1],2)),name=None,dir=(round(best[0][0]-best[1][0],1),round(best[0][1]-best[1][1],1)))); used.add(best[2])
        else: warn.append((pn,'circle without stem',c))
    # ---- diagonals = off-page chevrons / chassis ground
    diag=[s for s in red if s not in used and not H(s) and not V(s)]; used.update(diag)
    rest=[s for s in red if s not in used]
    # ---- blue bodies: touching clusters
    prim=[]
    for g in P['blue']:
        for it in g['items']:
            pts=[tuple(x) for x in it[1:]]
            if it[0]=='r':
                (x0,y0),(x1,y1)=pts; pts=[(x0,y0),(x1,y0),(x1,y1),(x0,y1),(x0,y0)]
            prim.append(dict(k=it[0],p=pts,w=g['w'],fill=g['fill'],dash=g['dash']))
    prim=[a for a in prim if not(a['k']=='l' and a['w']>1.2 and max(x for x,y in a['p'])-min(x for x,y in a['p'])+0*0>=0 and not any(t['t']=='J2900' for t in P['text']) and math.hypot(a['p'][0][0]-a['p'][1][0],a['p'][0][1]-a['p'][1][1])>17)]
    U=UF()
    for i,a in enumerate(prim):
        U.f(i)
    def bbox(p): xs=[x for x,y in p];ys=[y for x,y in p]; return min(xs),min(ys),max(xs),max(ys)
    BB=[bbox(a['p']) for a in prim]
    def touch(a,b):
        for x in a['p']:
            for m,n in zip(b['p'],b['p'][1:]):
                if segd(x,m,n)<.08: return True
        return False
    for i in range(len(prim)):
        for j in range(i):
            A,B=BB[i],BB[j]
            if A[0]>B[2]+.1 or B[0]>A[2]+.1 or A[1]>B[3]+.1 or B[1]>A[3]+.1: continue
            if touch(prim[i],prim[j]) or touch(prim[j],prim[i]): U.u(i,j)
    cl=collections.defaultdict(list)
    for i in range(len(prim)): cl[U.f(i)].append(i)
    cl=list(cl.values()); cb=[bbox([p for i in c for p in prim[i]['p']]) for c in cl]
    # ---- pins: remaining red axis lines; one end on a body
    pins=[]; txt=P['text']
    black=[t for t in txt if t['c']==0 and t['f']=='Courier' and .8<t['s']<.9 or (t['c']==0xff and t['f']=='Arial-B' and .8<t['s']<.9)]
    for s in rest:
        if not(H(s) or V(s)): continue
        ends=[]
        for e in s:
            hit=[k for k,c in enumerate(cl) if cb[k][0]-.1<=e[0]<=cb[k][2]+.1 and cb[k][1]-.1<=e[1]<=cb[k][3]+.1 and any(segd(e,m,n)<.09 for i in c for m,n in zip(prim[i]['p'],prim[i]['p'][1:]))]
            ends.append(hit)
        if ends[0] and not ends[1]: b,o,h=s[0],s[1],ends[0]
        elif ends[1] and not ends[0]: b,o,h=s[1],s[0],ends[1]
        else: warn.append((pn,'red line unresolved',s,[len(x) for x in ends])); continue
        pins.append(dict(b=b,o=o,cl=h[0]))
    P2=dict(page=pn,W=W,J=J,power=power,diag=diag,pins=pins,cl=cl,cb=cb,prim=prim,text=txt,nc=P['nc'],w=P['w'],h=P['h'],black=black)
    allp.append(P2)
    print(pn,'gnd',sum(p['kind']=='GND' for p in power),'pwr',sum(p['kind']=='PWR' for p in power),'pins',len(pins),'diag',len(diag),'clusters',len(cl))
json.dump(allp,open(OUT,'w'))
for w in warn: print(w)
