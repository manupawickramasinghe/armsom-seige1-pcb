import sys,math,collections,re,json
name={int(l.split()[1]):l.split()[3] for l in open('/root/w/rt_in.txt') if l.startswith('N ')}
L=collections.Counter(); V=collections.Counter(); D=collections.defaultdict(lambda:[0]*4)
for l in open(sys.argv[1]):
    q=l.split()
    if q[0]=='n': n=name[int(q[1])]
    elif q[0]=='p':
        v=list(map(int,q[2:])); N=[v[i:i+4] for i in range(0,len(v),4)]
        for a,b in zip(N,N[1:]): s=math.hypot(a[1]-b[1],a[2]-b[2])*.05; L[n]+=s; D[n][a[0]]+=s
    elif q[0]=='v': V[n]+=1
def show(t,ns):
    x=[L[n] for n in ns]; print(f'{t:26s} n={len(ns):2d} min {min(x):6.2f} max {max(x):6.2f} spread {max(x)-min(x):5.2f} mm  vias {[V[n] for n in ns]}')
if __name__=='__main__':
    for ch in 'AB':
        for b in(0,1): show(f'DDR {ch} byte {b}',[f'LPDDR4_DQ{i}_{ch}' for i in range(b*8,b*8+8)]+[f'LPDDR4_DM{b}_{ch}',f'LPDDR4_DQS{b}P_{ch}',f'LPDDR4_DQS{b}N_{ch}'])
        show(f'DDR {ch} cmd/clk',[f'LPDDR4_A{i}_{ch}' for i in range(6)]+[f'LPDDR4_CLK{p}_{ch}' for p in 'PN']+[f'LPDDR4_CKE{i}_{ch}' for i in(0,1)]+[n for n in L if re.match(rf'LPDDR4_CS\dn_{ch}',n)])
    for l in open('/root/w/pairs.txt'):
        a,b=l.split(); print(f'{a.split("/")[-1]:22s} {L[a]:6.2f} {L[b]:6.2f} skew {abs(L[a]-L[b]):5.2f} vias {V[a]},{V[b]} layers {[round(x,1) for x in D[a]]} {[round(x,1) for x in D[b]]}')
    print('total',round(sum(L.values())),'mm vias',sum(V.values()))
