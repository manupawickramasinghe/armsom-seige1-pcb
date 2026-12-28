import pymupdf,re,json
d=pymupdf.open('/root/w/src/SMD_V1.1.pdf'); S={}
for i,side in ((0,'top'),(1,'bottom')):
    for w in d[i].get_text('words'):
        if re.match(r'^[A-Z]{1,4}\d{3,5}$',w[4]): S.setdefault(w[4],[]).append((side,[round(v,2) for v in w[:4]]))
N=json.load(open('/root/w/net12.json')); C=set(N['comp']); T=set(S)
print('smd refs',len(T),'dups',{k:v for k,v in S.items() if len(v)>1})
print('in SCH only',sorted(C-T)); print('in SMD only',sorted(T-C))
json.dump(S,open('/root/w/smd.json','w'))
