import csv,collections,re
R=list(csv.DictReader(open('/mnt/project-files/banana-pi-m1s-reconstruction/docs/component_inventory.csv'))); G=collections.OrderedDict()
for r in R:
    if r['Reference'][0]=='H' or 'TP_1' in r['Package']: continue
    G.setdefault((r['Fitted'],r['Component'],r['Package'],r['Manufacturer'],r['Part number'],r['Confidence']),[]).append(r['Reference'])
k=lambda s:(re.match('[A-Z]+',s).group(0),int(re.search(r'\d+',s).group(0)))
for f,n in(('yes','bom_fitted'),('no','not_fitted')):
    with open(f'/root/w/fab/bom/{n}.csv','w',newline='') as o:
        w=csv.writer(o); w.writerow(['Item','Qty','References','Component','Package','Manufacturer','Part number','Confidence']); i=0
        for g,refs in sorted(G.items(),key=lambda t:k(t[1][0])):
            if g[0]==f: i+=1; w.writerow([i,len(refs),' '.join(sorted(refs,key=k)),g[1],g[2],g[3],g[4],g[5]])
        print(n,i,'lines',sum(len(v) for g,v in G.items() if g[0]==f),'parts')
