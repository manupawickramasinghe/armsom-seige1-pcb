import sys,fitz
for f in sys.argv[1:]:
    d=fitz.open(f); print(f,len(d),d.metadata)
    for i,p in enumerate(d):
        t=p.get_text("words"); print(i+1,p.rect,len(t),len(p.get_drawings()),len(p.get_images()), [w[4] for w in t if 'ITLE' in w[4].upper()][:3])
