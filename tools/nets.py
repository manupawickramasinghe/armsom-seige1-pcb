import sys,json,re,collections,math
import numpy as np
from scipy.optimize import linear_sum_assignment as LSA
IN,OUT=sys.argv[1:3]
exec(open('/root/w/scripts/netlist.py').read().split("REF=re")[0].split("IN,OUT=sys.argv[1:3]")[1])
REF=re.compile(r'^(TVS|CON|LED|FB|SW|[A-Z])\d{3,4}[A-Z]?$')
OFF=float(sys.argv[3]) if len(sys.argv)>3 else 0
warn=[]
def W_(*a): warn.append(a)
def glyph(t):
    L=t['r'][2]-t['r'][0] if t['d']==[1,0] else t['r'][3]-t['r'][1]
    x,y=t['o']
    return (x,y-.58,x+L,y) if t['d']==[1,0] else (x-.58,y-L,x,y)
def rd(a,b):
    dx=max(a[0]-b[2],b[0]-a[2],0);dy=max(a[1]-b[3],b[1]-a[3],0); return math.hypot(dx,dy)
def ctr(r): return ((r[0]+r[2])/2,(r[1]+r[3])/2)
PINNO=re.compile(r'^(\d{1,2}|[A-Z]{1,2}\d{1,2}|1[A-R]\d{1,2}|[AC])$')
UN=UF(); names=collections.defaultdict(set); comps={}; labels=[]; out=[]
for P in json.load(open(IN)):
    pn=P['page']; W=[tuple(map(tuple,w)) for w in P['W']]; txt=P['text']; prim=P['prim']; cl=P['cl']; cb=[tuple(b) for b in P['cb']]
    if OFF:
        for t in txt: t['f']='Courier'; t['b']=t['c']!=0 or bool(re.match(r'^(VCC|VDD|AVDD|DVDD|EVDD|VPL)',t['t']))
    pins=P['pins']; power=P['power']
    for p in pins: p['b']=tuple(p['b']);p['o']=tuple(p['o'])
    for p in power: p['at']=tuple(p['at'])
    n=lambda pt:(pn,)+tuple(pt)
    # special: battery holder pins drawn with a circle at the body
    if pn-OFF==18:
        big=[k for k in range(len(cl)) if cb[k][0]<=62<=cb[k][2] and cb[k][1]<=96<=cb[k][3]]
        k=max(big,key=lambda k:(cb[k][2]-cb[k][0])*(cb[k][3]-cb[k][1]))
        for y in (96.0,98.0): pins.append(dict(b=(61.4,y),o=(59.0,y),cl=k))
    for t in list(txt):
        if t['t']=='TVS2901ESD73034D': u=dict(t); u['t']='TVS2901'; t['t']='ESD73034D'; txt.append(u)
    # ---- merge clusters to gates
    G=UF(); K=range(len(cl))
    for k in K: G.f(k)
    np_=collections.Counter(p['cl'] for p in pins)
    ar=lambda b:(b[2]-b[0])*(b[3]-b[1])
    for i in K:
        for j in K:
            if i<j and rd(cb[i],cb[j])<.01 and (ar(cb[i])>0.01 or ar(cb[j])>0.01):
                # overlapping boxes: only merge if one is mostly inside the other
                a,b=cb[i],cb[j]; ox=min(a[2],b[2])-max(a[0],b[0]); oy=min(a[3],b[3])-max(a[1],b[1])
                if ox>=.6*min(a[2]-a[0],b[2]-b[0])-.01 and oy>=.6*min(a[3]-a[1],b[3]-b[1])-.01: G.u(i,j)
    caps=[k for k in K if np_[k]==1 and max(cb[k][2]-cb[k][0],cb[k][3]-cb[k][1])<2.2]
    for i in caps:
        for j in caps:
            if i<j:
                pi=next(p for p in pins if p['cl']==i);pj=next(p for p in pins if p['cl']==j)
                (x1,y1),(x2,y2)=pi['b'],pj['b']
                if (abs(x1-x2)<.05 and abs(abs(y1-y2)-1)<.15) or (abs(y1-y2)<.05 and abs(abs(x1-x2)-1)<.15):
                    # leads must point away from each other
                    v=((pi['o'][0]-x1)*(x1-x2)+(pi['o'][1]-y1)*(y1-y2)); w=((pj['o'][0]-x2)*(x2-x1)+(pj['o'][1]-y2)*(y2-y1))
                    if v>0 and w>0: G.u(i,j)
    for i in K:
        for j in K:
            if i<j and np_[i]==1 and np_[j]==1 and G.f(i)!=G.f(j):
                pi=next(p for p in pins if p['cl']==i);pj=next(p for p in pins if p['cl']==j)
                (x1,y1),(x2,y2)=pi['b'],pj['b']
                if abs(x1-x2)<.05 and 1.2<abs(y1-y2)<3.2:
                    mid=(x1,(y1+y2)/2)
                    for k in K:
                        if np_[k]==0 and cb[k][0]<mid[0]<cb[k][2] and cb[k][1]<=mid[1]<=cb[k][3]: G.u(i,j);G.u(i,k)
    gates=collections.defaultdict(lambda:dict(pins=[],cl=[]))
    for p in pins: gates[G.f(p['cl'])]['pins'].append(p)
    for k in K:
        if G.f(k) in gates: gates[G.f(k)]['cl'].append(k)
    gates=list(gates.values())
    for g in gates:
        bs=[cb[k] for k in g['cl']]; g['bb']=(min(b[0] for b in bs),min(b[1] for b in bs),max(b[2] for b in bs),max(b[3] for b in bs))
    # merge still split gates: orphan 1- or 2-pin pieces that sit in the same symbol
    # ---- pin numbers
    cand=[t for t in txt if ((t['c']==0 and t['f']=='Courier' and .8<t['s']<.9) or (t['c']==0xff and t['f']=='Arial-B' and .8<t['s']<.9)) and PINNO.match(t['t'])]
    C=np.full((len(pins),len(cand)),99.)
    for i,p in enumerate(pins):
        h=abs(p['b'][1]-p['o'][1])<.05; m=((p['b'][0]+p['o'][0])/2,(p['b'][1]+p['o'][1])/2)
        for j,t in enumerate(cand):
            g=ctr(glyph(t))
            if h!=(t['d']==[1,0]): continue
            d=math.hypot(g[0]-m[0],g[1]-m[1])
            if d<2.2: C[i,j]=d+(0 if t['c']==0 else 0)
    r,c=LSA(C)
    for i,j in zip(r,c):
        if C[i,j]<99: pins[i]['num']=cand[j]['t']; pins[i]['nd']=round(C[i,j],2); cand[j]['used']=1
    # ---- pin names
    nm=[t for t in txt if t['c']==0x4080 and t['f']=='Courier']
    C=np.full((len(pins),len(nm)),99.)
    for i,p in enumerate(pins):
        h=abs(p['b'][1]-p['o'][1])<.05
        for j,t in enumerate(nm):
            if h!=(t['d']==[1,0]): continue
            g=glyph(t)
            if h: a=abs(ctr(g)[1]-p['b'][1]); l=min(abs(g[0]-p['b'][0]),abs(g[2]-p['b'][0]))
            else: a=abs(ctr(g)[0]-p['b'][0]); l=min(abs(g[1]-p['b'][1]),abs(g[3]-p['b'][1]))
            if a<.45 and l<2.6: C[i,j]=a+.3*l
    if len(nm):
        r,c=LSA(C)
        for i,j in zip(r,c):
            if C[i,j]<99: pins[i]['name']=nm[j]['t']; nm[j]['used']=1
    for t in nm:
        if not t.get('used') and pn-OFF not in (8,14): W_(pn,'pin name unused',t['t'],t['o'])
    # ---- merges that need pin numbers
    def merge(a,b):
        a['pins']+=b['pins'];a['cl']+=b['cl']; bs=[a['bb'],b['bb']]; a['bb']=(min(x[0] for x in bs),min(x[1] for x in bs),max(x[2] for x in bs),max(x[3] for x in bs)); gates.remove(b)
    again=True
    while again:
        again=False
        for a in gates:
            for b in gates:
                if a is b: continue
                na=sorted(str(p.get('num')) for p in a['pins']); nb=sorted(str(p.get('num')) for p in b['pins']); d=rd(a['bb'],b['bb'])
                arc=lambda g:any(prim[i]['k']=='c' for k in g['cl'] for i in cl[k])
                if na==['1'] and nb==['2','3'] and d<.8: ok=1
                elif len(na)==2 and len(nb)==2 and arc(a) and arc(b) and abs(a['bb'][0]-b['bb'][0])<.6 and d<1.6 and sorted(na+nb)==['1','2','3','4']: ok=1
                elif na==['1'] and nb==['2'] and abs(a['pins'][0]['b'][1]-b['pins'][0]['b'][1])<.05 and 3<abs(a['pins'][0]['b'][0]-b['pins'][0]['b'][0])<6 and any(t['t'].startswith('SW') and rd(glyph(t),a['bb'])<4 for t in txt): ok=1
                elif na==['1','1'] and nb==['2','2'] and d<1.2: ok=1
                else: ok=0
                if ok: merge(a,b); again=True; break
            if again: break
    if pn-OFF==20:
        order='OVCJ TESTJ XOUT XIN DM4 DP4 DM3 DP3 DM2 DP2 DM1 DP1 REXT DMU DPU XRSTJ VBUSM BUSJ VDD5 VD33 DRV LED1 LED2 PWRJ GND'.split()
        for p in pins:
            if p.get('name') in order:
                k=str(order.index(p['name'])+1)
                if p.get('num') not in (None,k): W_(pn,'U2400 order clash',p['name'],p['num'],k)
                p['num']=k; p['inferred']=1
    for g in gates:
        if len(g['pins'])==2 and all('num' not in p for p in g['pins']):
            s2=sorted(g['pins'],key=lambda p:(p['o'][0],p['o'][1]))
            for i,p in enumerate(s2): p['num']=str(i+1); p['inferred']=1
        if len(g['pins'])==1 and 'num' not in g['pins'][0]: g['pins'][0]['num']='1'; g['pins'][0]['inferred']=1
    if pn-OFF==25:
        hd=[g for g in gates if g['bb'][0]>85 and g['bb'][2]<99 and 8<g['bb'][1] and g['bb'][3]<40]
        while len(hd)>1: merge(hd[0],hd.pop())
        tv=next(g for g in gates if len(g['pins'])==20)
        b=dict(pins=[p for p in tv['pins'] if p['o'][1]>20],cl=tv['cl'],bb=(59.0,20.0,66.0,26.0)); tv['pins']=[p for p in tv['pins'] if p['o'][1]<20]; tv['bb']=(59.0,14.0,66.0,20.0); gates.append(b)
    for g in list(gates):
        ns=sorted(p.get('num','') for p in g['pins'])
        if ns==['1','1','2','2']:
            ys=sorted({p['o'][1] for p in g['pins']})
            if len(ys)==2:
                h=[p for p in g['pins'] if p['o'][1]==ys[1]]; g['pins']=[p for p in g['pins'] if p['o'][1]==ys[0]]
                bb=g['bb']; g['bb']=(bb[0],ys[0]-.9,bb[2],ys[0]+.9); gates.append(dict(pins=h,cl=g['cl'],bb=(bb[0],ys[1]-.9,bb[2],ys[1]+.9)))
    # ---- reference designators
    refs=[t for t in txt if REF.match(t['t']) and (t['b'] or t['t'][0]=='J') and t['c'] in (0x80,0xa0,0xff) or (REF.match(t['t']) and t['c']==0x80 and re.match(r'^(R|C|L|U|Q|D|J|TVS|CON|LED|FB|SW|H|T|Y)\d{4}',t['t']) and t['t']!='C0402' and not re.match(r'^[RCL]0\d\d\d$',t['t']))]
    refs=[t for t in refs if not (re.match(r'^[RCL](0\d{3})$',t['t']) or (t['t']=='C1206' and not t['b']) or t['t']=='S8050')]
    C=np.full((len(gates),len(refs)),999.)
    for i,g in enumerate(gates):
        pb=[g['bb']]+[(min(p['b'][0],p['o'][0]),min(p['b'][1],p['o'][1]),max(p['b'][0],p['o'][0]),max(p['b'][1],p['o'][1])) for p in g['pins']]
        for j,t in enumerate(refs):
            gl=glyph(t); C[i,j]=rd(gl,g['bb'])+.05*math.hypot(ctr(gl)[0]-ctr(g['bb'])[0],ctr(gl)[1]-ctr(g['bb'])[1])
            # part letter must suit the pin count
            two=len(g['pins'])==2
            if t['t'][0] in 'RC' and t['t'][:3]!='CON' and not two: C[i,j]+=50
            if re.match(r'^[UQJ]',t['t']) and two: C[i,j]+=50
    if len(gates)!=len(refs): W_(pn,'gates',len(gates),'refs',len(refs))
    r,c=LSA(C); gr={}
    for i,j in zip(r,c): gates[i]['ref']=refs[j]['t']; gates[i]['rd']=round(C[i,j],2); refs[j]['used']=1; gates[i]['rt']=refs[j]
    for i,g in enumerate(gates):
        if 'ref' not in g: W_(pn,'gate without ref',g['bb'],len(g['pins']))
        elif g['rd']>4: W_(pn,'far ref',g['ref'],g['rd'],g['bb'])
    for t in refs:
        if not t.get('used'): W_(pn,'ref unused',t['t'],t['o'])
    P['refs']=refs; P['gates']=gates
    # ---- nets
    pts=set()
    for a,b in W: UN.u(n(a),n(b)); pts|={a,b}
    att=pts|{p['o'] for p in pins}|{p['at'] for p in power}
    for x in att:
        UN.f(n(x))
        for a,b in W:
            if onseg(x,a,b,.03): UN.u(n(x),n(a))
    for j in P['J']:
        on=[w for w in W if onseg(j,w[0],w[1],.06)]
        for w in on[1:]: UN.u(n(on[0][0]),n(w[0]))
        if len(on)<1: W_(pn,'junction off wires',j)
    # crossings without a dot stay unconnected
    # power names
    pw=[p for p in power if p['kind']=='PWR']; pt=[t for t in txt if t['c'] in (0,0x80,0xa0,0xff) and t['f']=='Courier' and t['b'] and .8<t['s']<.9 and re.match(r'^[A-Z][A-Z0-9_]+$',t['t'])]
    pt=[t for t in pt if (t['c']==0 or t['t'].startswith('V')) and not REF.match(t['t'])]
    C=np.full((len(pw),len(pt)),99.)
    for i,p in enumerate(pw):
        for j,t in enumerate(pt):
            g=glyph(t); d=rd(g,(p['c'][0]-.3,p['c'][1]-.3,p['c'][0]+.3,p['c'][1]+.3))
            C[i,j]=d if d<2.5 else 99
    if pw:
        r,c=LSA(C)
        for i,j in zip(r,c):
            if C[i,j]<99: pw[i]['name']=pt[j]['t']; pt[j]['used']=1; pw[i]['nd']=round(C[i,j],2)
    for p in pw:
        if not p['name']: W_(pn,'power without name',p['at'])
    for t in pt:
        if not t.get('used'): W_(pn,'power name unused',t['t'],t['o'])
    for p in power:
        if p['name']: names[n(p['at'])].add(('P',p['name'])); labels.append((pn,'power',p['name'],p['at'],p['dir']))
    # labels
    ends=collections.Counter([e for w in W for e in w]); freeends=set(pts)|{p['o'] for p in pins}
    lab=[t for t in txt if t['c'] in (0xff0000,0xff00) and .8<t['s']<.95 and not t['t'].startswith('[') and t['t'] not in ('NC','DNP') and re.match(r'^[A-Z0-9][A-Z0-9_/#+\-n]*$',t['t'])]
    chev=[tuple(map(tuple,s)) for s in P['diag']]
    for t in lab:
        g=glyph(t); h=t['d']==[1,0]; best=None
        # chevron right next to the text?
        near=[s for s in chev if rd(g,(min(s[0][0],s[1][0]),min(s[0][1],s[1][1]),max(s[0][0],s[1][0]),max(s[0][1],s[1][1])))<(2.4 if '[' not in t['t'] else 0)]
        row=(t['o'][1]-.13) if h else (t['o'][0]-.13)
        opts=[]
        if near:
            for e in freeends:
                a=e[1] if h else e[0]
                if abs(a-row)<.45:
                    # chevrons between e and the text
                    lo,hi=(g[0],g[2]) if h else (g[1],g[3]); v=e[0] if h else e[1]
                    gap=max(lo-v,v-hi,0)
                    if gap<4.6 and any(abs((s[0][1] if h else s[0][0])-row)<.75 and min(math.hypot(z[0]-e[0],z[1]-e[1]) for z in s)<.56 for s in chev): opts.append((gap,e))
        if opts: best=('off',min(opts)[1])
        else:
            o2=[]
            for a,b in W+[(p['b'],p['o']) for p in pins]:
                hw=abs(a[1]-b[1])<.05; vw=abs(a[0]-b[0])<.05
                if h and hw:
                    dy=a[1]-t['o'][1]; lo,hi=sorted((a[0],b[0])); ov=min(hi,g[2])-max(lo,g[0])
                    if -.05<dy<.8 and ov>.2: o2.append((dy-.02*ov,(max(lo,min(hi,g[0])),a[1]),a))
                if not h and vw:
                    dx=a[0]-t['o'][0]; lo,hi=sorted((a[1],b[1])); ov=min(hi,g[3])-max(lo,g[1])
                    if -.05<dx<.8 and ov>.2: o2.append((dx-.02*ov,(a[0],max(lo,min(hi,g[3]))),a))
            if o2: m=min(o2); best=('wire',m[2],m[1])
        if not best: W_(pn,'label not attached',t['t'],t['o'],t['d']); continue
        node=n(best[1])
        if best[0]=='wire' and best[1] not in pts and best[1] in {p['b'] for p in pins}:
            node=n(next(p['o'] for p in pins if p['b']==best[1]))
        names[node].add(('L',t['t'])); labels.append((pn,best[0],t['t'],best[1] if best[0]=='off' else best[2],t['d'])); t['att']=1
    P['bad']=0
    out.append(P)
# hier ports of the power page and chassis grounds
def add(pn,pt,name,kind='P'):
    names[(pn,)+pt].add((kind,name)); labels.append((pn,'power',name,pt,(0,1)))
    UN.f((pn,)+pt)
for P in out:
    pn=P['page']; k=pn-OFF
    if k==23: add(pn,(119.0,28.0),'PHY1_RJ45_GND'); add(pn,(156.0,29.0),'PHY1_RJ45_GND')
    if k==24: add(pn,(158.0,28.0),'PHY2_RJ45_GND'); add(pn,(154.0,63.0),'PHY2_RJ45_GND')
    if k==19:
        for nm_,x,y in (('VDD_LOGIC',0,31.0),('VDD_ARM',0,33.0)):
            c=[e for w in P['W'] for e in w if abs(e[1]-y)<.05 and (abs(e[0]-56)<1.1 or abs(e[0]-140)<1.1)]
            c=[e for e in c if (e[0]<100)==(nm_=='VDD_LOGIC')]
            if c: add(pn,tuple(max(c)),nm_)
            else: W_(pn,'port not found',nm_)
    for pt in [(p[3]) for p in labels if p[0]==pn and p[1]=='power']:
        for w in P['W']:
            if onseg(pt,w[0],w[1],.03): UN.u((pn,)+tuple(pt),(pn,)+tuple(w[0]))
# ---- global nets
byname=collections.defaultdict(list)
for nd,s in names.items():
    for k,x in s: byname[x].append(nd)
for x,l in byname.items():
    for a in l[1:]: UN.u(l[0],a)
nn=collections.defaultdict(set)
for nd,s in names.items(): nn[UN.f(nd)]|=s
comp=collections.defaultdict(dict); nets=collections.defaultdict(list); info={}
for P in out:
    pn=P['page']
    for g in P['gates']:
        ref=g.get('ref','?%d_%s'%(pn,g['bb'])); base=re.sub(r'(?<=\d)[A-Z]$','',ref); g['base']=base
        for p in g['pins']:
            root=UN.f((pn,)+tuple(p['o'])); p['net']=str(root)
            if 'num' not in p: W_(pn,'pin without number',ref,p.get('name'),p['o']); p['num']='?'+str(p['o'])
            if p['num'] in comp[base]: W_(pn,'duplicate pin',base,p['num'],p['o'])
            comp[base][p['num']]=dict(net=root,name=p.get('name'),page=pn)
            nets[root].append((base,p['num']))
netname={}
for r,l in nets.items():
    s=sorted(nn.get(r,()),key=lambda k:(k[0]!='P',k[1]))
    pn_=[x for k,x in s if k=='P']; ln=[x for k,x in s if k=='L']
    if len(set(pn_))>1: W_('several power names on a net',pn_)
    if pn_: netname[r]=pn_[0]
    elif ln: 
        if len(ln)>1: W_('several labels on a net',ln)
        netname[r]=ln[0]
    elif len(l)==1: netname[r]='unconnected-(%s-Pad%s)'%l[0]
    else: a=sorted(l)[0]; netname[r]='Net-(%s-Pad%s)'%a
for r,s in nn.items():
    if r not in nets: W_('name with no pin',s)
for b in comp.values():
    for p in b.values(): p['net']=netname[p['net']]
N=collections.defaultdict(list)
for r,l in nets.items(): N[netname[r]]+=l
for k,l in N.items():
    if len(l)==1 and not k.startswith('unconnected'): W_('one-pin net',k,l)
json.dump(dict(comp=comp,nets=N,labels=labels,pages=out),open(OUT,'w'),default=str)
print('components',len(comp),'nets',len(N),'pins',sum(len(x) for x in comp.values()))
for w in warn: print(*w)
