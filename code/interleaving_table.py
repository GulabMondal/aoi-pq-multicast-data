"""Best coded batch when 1, 2 or 4 groups are interleaved (simulation). Writes data/interleaving.json."""
import ctypes, json, math, os, subprocess, tempfile
import numpy as np
from common import two_state
so=os.path.join(tempfile.mkdtemp(),"i.so"); subprocess.run(["gcc","-O3","-march=native","-shared","-fPIC","-o",so,os.path.join(os.path.dirname(os.path.abspath(__file__)),"interleaving.c")],check=True)
L=ctypes.CDLL(so); L.inter.restype=ctypes.c_double; L.inter.argtypes=[ctypes.c_char_p,ctypes.c_long]+[ctypes.c_int]*4; rng=np.random.default_rng(3); out=[]
for D,N,S,name in ((12000,500,2420,"500x24 ML-DSA-44"),(64000,500,2420,"500x128 ML-DSA-44"),(64000,500,64,"500x128 Ed25519")):
    for B in (1.5,3.,10.,25.):
        x,y=[two_state(.2,B,4000000,rng).tobytes() for _ in range(2)]; row=[]
        for dp in (1,2,4):
            c=[]
            for g in (2,4,8,12,16,24,32,48,64):
                if g%dp: continue
                k=math.ceil((math.ceil(N/g)*(D//N)+S)/1024)
                for n in sorted({k,k+1,k+2,k+3,math.ceil(1.25*k),math.ceil(1.5*k),math.ceil(1.75*k),2*k,3*k}):
                    if not row or k+n*g/2<row[0][0]*1.5: c.append((L.inter(x,len(x),k,n,g,dp),k,n,g))
            z=min(c); row.append((L.inter(y,len(y),*z[1:],dp),)+z[1:])
        out.append((name,B,row)); print(name,B,[round(r[0],1) for r in row],[r[1:] for r in row],flush=True)
json.dump(out,open("data/interleaving.json","w"))
