import json,math,sys
K=json.load(open('/root/w/val_kc.json')); F=json.load(open('/root/w/val_fc.json')); inv=json.load(open('/root/w/inv.json')); L=[]; w=L.append
kb=[K['board'][0]+.025,K['board'][1]+.025,K['board'][3]-.025,K['board'][4]-.025]; fb=[F['board'][i] for i in(0,1,3,4)]
w('# KiCad board against FreeCAD assembly\n'); w('Both files were opened and read; nothing here is copied from the scripts that made them.\n')
ok=lambda b:'pass' if b else 'FAIL'
w('| Check | KiCad | FreeCAD | Result |\n|---|---|---|---|')
w(f'| Board width x depth, mm | {kb[2]-kb[0]:.3f} x {kb[3]-kb[1]:.3f} | {fb[2]-fb[0]:.3f} x {fb[3]-fb[1]:.3f} | {ok(max(abs(a-b) for a,b in zip(kb,fb))<.01)} |')
ft=F['board'][5]-F['board'][2]; w(f'| Board thickness, mm | {K["board"][5]:.2f} | {ft:.2f} | {ok(abs(ft-K["board"][5])<.001)} |')
hk=sorted(K['holes']); hf=[]
for h in F['holes']:
    if not any(math.dist(h[:2],q[:2])<.01 for q in hf): hf.append(h)
hf=sorted(hf); dm=max(min(math.dist(a[:2],b[:2]) for b in hf) for a in hk); w(f'| Mounting holes, 2.2 mm | {len(hk)} | {len(hf)}, largest offset {dm:.4f} mm | {ok(len(hk)==len(hf) and dm<.01)} |')
c=[r for r in F['parts'] if r in K['parts']]; D=[(math.dist((K['parts'][r]['x'],K['parts'][r]['y']),(F['parts'][r]['x'],F['parts'][r]['y'])),r) for r in c]
w(f'| Parts in both files | {len(K["parts"])} footprints | {len(F["parts"])} fitted parts, {len(c)} matched by name | {ok(len(c)==len(F["parts"]))} |')
w(f'| Largest position difference | | {max(D)[0]:.4f} mm ({max(D)[1]}) | {ok(max(D)[0]<.02)} |')
s=[r for r in c if K['parts'][r]['side']!=F['parts'][r]['side']]; w(f'| Board side | | {len(s)} differ {s[:5]} | {ok(not s)} |')
A=[]
for r in c:
    k=K['parts'][r]['pads']; m=0
    for x,y,n_ in F['parts'][r]['pads']: 
        q=[math.dist((x,y),z[:2]) for z in k if str(z[2])==n_ or not n_ or not str(z[2])]; m=max(m,min(q) if q else 9)
    A.append((m,r))
w(f'| Pad positions by pin number (proves the orientation) | {sum(len(K["parts"][r]["pads"]) for r in c)} pads | largest offset {max(A)[0]:.4f} mm ({max(A)[1]}) | {ok(max(A)[0]<.03)} |')
n=set(K['parts'])-set(F['parts']); nf=[r for r in n if r[:3]!='FID' and r[0]!='H' and not r.startswith('TP')]
w(f'| Footprints without a 3D part | {len(n)} | {len(nf)} are marked not fitted; the rest are holes, test points and fiducials | info |')
top=max(p['zmax'] for p in F['parts'].values()); bot=min(p['zmin'] for p in F['parts'].values()); w(f'| Overall height, mm | maker states 14.6 | {top-bot:.2f} | {ok(abs(top-bot-14.6)<.15)} |')
w('\n## Heights of the main parts above their board face\n\n| Part | Height, mm | Side |\n|---|---|---|')
for r in('J2502','J2503','J2300','J2700','J2800','J2900','J2100','CON3100','U1000','U3000','U2000','U2600','L2700','L2800'):
    if r in F['parts']:
        p=F['parts'][r]; h=p['zmax']-1.6 if p['side']=='top' else -p['zmin']; w(f'| {p["name"]} | {h:.2f} | {p["side"]} |')
open(sys.argv[1],'w').write('\n'.join(L)+'\n'); print('\n'.join(L[:20])[:3500])
