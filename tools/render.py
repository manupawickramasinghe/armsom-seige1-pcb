import sys,pymupdf
f,o,dpi=sys.argv[1:4]
d=pymupdf.open(f)
for i,p in enumerate(d): p.get_pixmap(dpi=int(dpi)).save(f"{o}/p{i+1:02d}.png")
