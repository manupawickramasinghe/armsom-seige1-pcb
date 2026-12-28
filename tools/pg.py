import sys,pymupdf
f,o,dpi=sys.argv[1:4]; d=pymupdf.open(f); print(f,len(d),d[0].rect)
for i in map(int,sys.argv[4:]): d[i].get_pixmap(dpi=int(dpi)).save(f"{o}_{i+1}.png")
