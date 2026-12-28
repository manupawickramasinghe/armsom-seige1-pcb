import json,sys,collections,xml.etree.ElementTree as ET
r=ET.parse(sys.argv[1]).getroot(); m=json.load(open('/root/w/net12.json'))
kn={}; 
for n in r.iter('net'):
    s=frozenset((x.get('ref'),x.get('pin')) for x in n.iter('node'))
    for x in s: kn[x]=(n.get('name'),s)
cs=[c.get('ref') for c in r.iter('comp')]; print('kicad comps',len(cs),len(set(cs)),'ref',len(m['comp']), set(m['comp'])^set(cs))
bad=0; tot=0; nm=0
allp={(b,p) for b in m['comp'] for p in m['comp'][b]}
print('pins',len(allp),len(kn),list(allp-set(kn))[:5],list(set(kn)-allp)[:5])
for name,l in m['nets'].items():
    s=frozenset(map(tuple,l)); got={kn[x][1] for x in s if x in kn}
    if got!={s}:
        bad+=1
        if bad<25: print('DIFF',name,len(s),[ (kn[next(iter(g))][0],len(g),list(g-s)[:3]) for g in got][:4])
    elif kn[next(iter(s))][0].replace('{slash}','/').split('/')[-1]!=name.split('/')[-1]: nm+=1
print('nets',len(m['nets']),'different',bad,'name differs',nm)
