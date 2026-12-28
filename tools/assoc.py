import json,math,collections,re
D=json.load(open('/root/w/place.json')); N=json.load(open('/root/w/net12.json')); A=json.load(open('/root/w/attrs.json'))
comp=N['comp']; R={}; used={'top':set(),'bottom':set()}
def bb(v): return min(q[0] for q in v),min(q[1] for q in v),max(q[0] for q in v),max(q[1] for q in v)
PADS={}
for side in D:
    P=D[side]['pads']; o=[]
    for p in P:
        if p['k']=='c': o.append(dict(k='c',x=p['x'],y=p['y'],w=2*p['r'],h=2*p['r']))
        else:
            b=bb(p['v']); o.append(dict(k='p',x=(b[0]+b[2])/2,y=(b[1]+b[3])/2,w=b[2]-b[0],h=b[3]-b[1],v=[(round(q[0]-(b[0]+b[2])/2,4),round(q[1]-(b[1]+b[3])/2,4),q[2]) for q in p['v']]))
    PADS[side]=o; D[side]['abb']=[bb(a['v']) for a in D[side]['asm']]
info={}
# two passes: parts with most pins first
where={t[0]:(s,t[1],t[2],t[3]) for s in D for t in D[s]['text']}
def outline(ref):
    s,x,y,_=where[ref]; best=None
    for i,b in enumerate(D[s]['abb']):
        if b[0]-.05<=x<=b[2]+.05 and b[1]-.05<=y<=b[3]+.05:
            a=(b[2]-b[0])*(b[3]-b[1]); c=math.hypot((b[0]+b[2])/2-x,(b[1]+b[3])/2-y)
            if a<.05: continue
            if best is None or a<best[0]: best=(a,i,b,c)
    return best
two=[r for r in comp if len(comp[r])<=2 and r[0]!='H' and r[0]!='T' or r[0]=='T' and r[:3]=='TVS' and len(comp[r])==2]
big=[r for r in comp if r not in two]
owner={}
for r in big:
    s,x,y,_=where[r]; o=outline(r); info[r]=dict(side=s,tx=x,ty=y,outline=o[1] if o else None,obb=o[2] if o else None,pads=[])
# passives: pair of same-size pads symmetric about the text
for r in two:
    s,x,y,_=where[r]; o=outline(r); cx,cy=(x,y)
    if o and o[3]<1.0: cx,cy=(o[2][0]+o[2][2])/2,(o[2][1]+o[2][3])/2
    c=[]
    near=[(i,p) for i,p in enumerate(PADS[s]) if abs(p['x']-cx)<3.2 and abs(p['y']-cy)<3.2]
    for i,p in near:
        for j,q in near:
            if i<j and abs(p['x']-cx)<4 and abs(p['y']-cy)<4 and abs(q['x']-cx)<4 and abs(q['y']-cy)<4:
                if abs(p['w']-q['w'])<.03 and abs(p['h']-q['h'])<.03 or abs(p['w']-q['w'])<.03 and abs(p['h']-q['h'])<.03:
                    e=math.hypot((p['x']+q['x'])/2-cx,(p['y']+q['y'])/2-cy); d=math.hypot(p['x']-q['x'],p['y']-q['y'])
                    if e<(.25 if r[:3]!='LED' else .7): c.append((e+.1*d,i,j,e,d))
    c.sort(); info[r]=dict(side=s,tx=x,ty=y,outline=o[1] if o else None,obb=o[2] if o else None,cand=c[:4],pads=[])
    if not c: print('no pad pair',r,A[r].get('fp'),s,round(x,2),round(y,2)); continue
    info[r]['pads']=[c[0][1],c[0][2]]
    for k in c[0][1:3]:
        if (s,k) in owner: print('pad clash',r,owner[(s,k)])
        owner[(s,k)]=r
def bd(p,b): return math.hypot(max(b[0]-p['x'],p['x']-b[2],0),max(b[1]-p['y'],p['y']-b[3],0))
for s_ in PADS:
    B=[r for r in big if info[r]['side']==s_]
    for k,p in enumerate(PADS[s_]):
        if (s_,k) in owner: continue
        c=[]
        for r in B:
            I=info[r]; b=I['obb'] or (I['tx']-.1,I['ty']-.1,I['tx']+.1,I['ty']+.1); d=bd(p,b); lim=2.0 if r[0] in 'JU' or r[:3]=='CON' else 1.0
            if d<=lim: c.append((d,(b[2]-b[0])*(b[3]-b[1]),r))
        if c:
            r=min(c)[2]; info[r]['pads'].append(k); owner[(s_,k)]=r
bad=[]
for r in comp:
    a,b=len(comp[r]),len(info[r]['pads'])
    if a!=b: bad.append((r,a,b,A[r].get('fp',['?'])[0]))
print(len(bad),bad)
for s in PADS:
    un=[(round(p['x'],2),round(p['y'],2),round(p['w'],2),round(p['h'],2)) for k,p in enumerate(PADS[s]) if (s,k) not in owner]; print(s,'unowned',len(un),un[:40])
json.dump(dict(info=info,pads=PADS),open('/root/w/assoc.json','w'))
# size classes
g=collections.defaultdict(collections.Counter)
for r in two:
    I=info[r]
    if I['pads']:
        p,q=[PADS[I['side']][k] for k in I['pads']]; d=math.hypot(p['x']-q['x'],p['y']-q['y']); g[(re.match('[A-Z]+',r).group(0),A[r].get('fp',['?'])[0])][(round(d,2),tuple(sorted((round(p['w'],2),round(p['h'],2)))) )]+=1
for k,v in g.items(): print(k,dict(v))
