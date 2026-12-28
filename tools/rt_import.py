# router output -> tracks and vias in the KiCad board (inside the KiCad image)
import pcbnew,sys,json
OX,OY=.0181,.0402; G=.05
src,dst=sys.argv[1:3]; b=pcbnew.LoadBoard(src); V=lambda x,y:pcbnew.VECTOR2I(pcbnew.FromMM(x*G+40+OX),pcbnew.FromMM(y*G+40+OY))
LY=[pcbnew.F_Cu,pcbnew.In2_Cu,pcbnew.In3_Cu,pcbnew.B_Cu]; TW=[.1,.25]; VD=[(.3,.15),(.45,.2)]
name={int(l.split()[1]):l.split()[3].replace('~',' ') for l in open('/w/rt_in.txt') if l.startswith('N ')}
for t in list(b.GetTracks()): b.Remove(t)
e=b.FindFootprintByReference('U2000').GetBoundingBox(False); e.Inflate(pcbnew.FromMM(.05)); nt=nv=0; seen=set()
for l in open('/w/rt_use.txt'):
    q=l.split()
    if q[0]=='n': net=b.FindNet(name[int(q[1])]); 
    elif q[0]=='p':
        v=list(map(int,q[2:])); N=[tuple(v[i:i+4]) for i in range(0,len(v),4)]
        # merge collinear runs of one width
        E=[min(N[i][3],N[i+1][3]) for i in range(len(N)-1)]; i=0
        while i<len(N)-1:
            d=(N[i+1][1]-N[i][1],N[i+1][2]-N[i][2]); c=E[i]; j=i+1
            while j<len(N)-1 and (N[j+1][1]-N[j][1],N[j+1][2]-N[j][2])==d and E[j]==c: j+=1
            a,z=V(N[i][1],N[i][2]),V(N[j][1],N[j][2]); k=(q[0],net.GetNetname(),N[i][0],min((a.x,a.y),(z.x,z.y)),max((a.x,a.y),(z.x,z.y)))
            if a!=z and k not in seen:
                seen.add(k); t=pcbnew.PCB_TRACK(b); t.SetStart(a); t.SetEnd(z); t.SetLayer(LY[N[i][0]]); w=TW[c]
                if c==0 and N[i][0]==0 and (e.Contains(a) or e.Contains(z)): w=.08
                t.SetWidth(pcbnew.FromMM(w)); t.SetNet(net); b.Add(t); nt+=1
            i=j
    elif q[0]=='v':
        p=V(int(q[1]),int(q[2])); k=('v',net.GetNetname(),p.x,p.y)
        if k in seen: continue
        seen.add(k); t=pcbnew.PCB_VIA(b); t.SetPosition(p); d,h=VD[int(q[3])]; t.SetWidth(pcbnew.FromMM(d)); t.SetDrill(pcbnew.FromMM(h)); t.SetNet(net); t.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu); b.Add(t); nv+=1
pcbnew.SaveBoard(dst,b); print('tracks',nt,'vias',nv)
