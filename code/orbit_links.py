"""ORBIT Wi-Fi records (CRAWDAD rutgers/noise, https://doi.org/10.15783/C7B59W): two-state model fitted and tested on the same short record.
Usage: python orbit_links.py FOLDER   where FOLDER/*/*/* holds the trace files (first column = sequence number of each received frame). Writes ../data/orbit_links.csv."""
import csv, glob, os, sys
import numpy as np
from common import exact, fit, rep
SIX=[(13,13,13,1),(13,20,13,1),(9,15,9,2),(11,11,6,2),(7,7,6,3),(5,5,5,5)]
rows=[]; F=sys.argv[1]
for f in sorted(glob.glob(os.path.join(F,"*","*","*"))):
    q=[int(l.split()[0]) for l in open(f) if l.strip()]
    if not q: continue
    x=np.zeros(max(300,max(q)+1),np.uint8); x[q]=1
    if not .01<=1-x.mean()<=.4: continue
    p,B=fit(x[None]); r=[os.path.relpath(f,F).replace(os.sep,"/"),len(x),p,B]
    for y in SIX: a=rep(x,*y)[0]; r+=[a if a<1e9 else "",exact(*y,p,max(B,1.000001/(1-p)))[0]]
    rows.append(r)
name=lambda y:"_".join(map(str,y))
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","data","orbit_links.csv"),"w",newline="") as fh: w=csv.writer(fh); w.writerow(["record","packets","loss","mean_burst"]+[c+name(y) for y in SIX for c in ("measured_age_","two_state_age_")]); w.writerows(rows)
a=np.array([[np.nan if v=="" else v for v in r[4:]] for r in rows]).reshape(len(rows),6,2); ok=np.isfinite(a[:,:,0]); g=ok[:,0]&ok[:,1]
print("links",len(rows),"| median absolute error %.1f%%"%np.median(abs(100*(a[:,:,1]/a[:,:,0]-1))[ok]),"| 20 or 13 packets: links",g.sum(),"two-state model right %.1f%%"%(100*((a[g,1,0]<a[g,0,0])==(a[g,1,1]<a[g,0,1])).mean()))
