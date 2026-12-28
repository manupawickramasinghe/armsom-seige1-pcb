import sys,math,collections,re,json
sys.argv=[sys.argv[0]]+sys.argv[1:]; exec(open('/root/w/scripts/lens.py').read().split("def show")[0])
from scipy.spatial import cKDTree
PT=collections.defaultdict(list)
for l in open(sys.argv[1]):
    q=l.split()
    if q[0]=='n': n=name[int(q[1])]
    elif q[0]=='p':
        v=list(map(int,q[2:])); PT[n]+=[(v[i]*1000,v[i+1]*.05,v[i+2]*.05) for i in range(0,len(v),4)]
def coup(a,b):
    if not PT[a] or not PT[b]: return 0
    d,_=cKDTree(PT[b]).query(PT[a]); return 100*sum(d<=.36)/len(d)
O=[]; w=O.append
w('# Routed length report\n\nLengths are centre-line track lengths in mm, without via barrels or package lengths. The layout is a reconstruction: these are the numbers of our own routing, not of the factory board.\n')
w('## LPDDR4X groups\n\n| Group | Nets | Shortest | Longest | Spread | Spread as time, ps (6.6 ps/mm) |\n|---|---|---|---|---|---|')
def g(t,ns):
    x=[L[n] for n in ns]; w(f'| {t} | {len(ns)} | {min(x):.2f} | {max(x):.2f} | {max(x)-min(x):.2f} | {(max(x)-min(x))*6.6:.0f} |')
for ch in 'AB':
    for b in(0,1): g(f'Channel {ch}, byte {b} (DQ, DM, DQS)',[f'LPDDR4_DQ{i}_{ch}' for i in range(b*8,b*8+8)]+[f'LPDDR4_DM{b}_{ch}',f'LPDDR4_DQS{b}P_{ch}',f'LPDDR4_DQS{b}N_{ch}'])
    g(f'Channel {ch}, address, CS and clock',[n for n in L if re.match(rf'LPDDR4_(A\d|CLK[PN]|CS\dn)_{ch}$',n)])
w('\n## Differential pairs\n\nCoupled = share of the first track that runs next to the second one on the same layer (centre distance up to 0.36 mm).\n\n| Pair | Length P | Length N | Skew | Vias P / N | Coupled |\n|---|---|---|---|---|---|')
wk=[]
for l in open('/root/w/pairs.txt'):
    a,b=l.split(); s=abs(L[a]-L[b]); c=coup(a,b); wk.append((s,c,a)); w(f'| {a.split("/")[-1]} | {L[a]:.2f} | {L[b]:.2f} | {s:.2f} | {V[a]} / {V[b]} | {c:.0f}% |')
w(f'\n{sum(1 for s,_,_ in wk if s<=.25)} of {len(wk)} pairs are within 0.25 mm; the largest skew is {max(wk)[0]:.2f} mm ({max(wk)[2].split("/")[-1]}). {sum(1 for _,c,_ in wk if c<50)} pairs are coupled over less than half of their length.\n')
w(f'Total track length {sum(L.values()):.0f} mm, {sum(V.values())} vias, {len(L)} routed nets.')
open(sys.argv[2],'w').write('\n'.join(O)+'\n'); print('\n'.join(O[4:12])); print(O[-2],O[-1])
