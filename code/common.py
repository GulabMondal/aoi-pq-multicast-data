"""Shared helpers: load the public loss traces, fit a two-state channel, replay a scheme on a trace. Needs gcc, design_tool.py, exact_age.c, trace_replay.c."""
import collections, csv, ctypes, io, os, subprocess, tempfile, zipfile
import numpy as np
from design_tool import exact, best, lower, mean_wait, quantiles
_h=os.path.dirname(os.path.abspath(__file__)); _d=ctypes.c_double
_so=os.path.join(tempfile.mkdtemp(),"replay.so"); subprocess.run(["gcc","-O3","-march=native","-shared","-fPIC","-o",_so,os.path.join(_h,"trace_replay.c")],check=True)
_r=ctypes.CDLL(_so); _r.replay.argtypes=[ctypes.c_char_p,ctypes.c_long]+[ctypes.c_int]*4+[ctypes.POINTER(_d)]
def rep(x,kd,n,m,g):
    """mean age and delivery when trace x (1 = received) is replayed over every start phase"""
    o=(_d*2)(); _r.replay(np.ascontiguousarray(x,np.uint8).tobytes(),len(x),kd,n,m,g,o); return o[0],o[1]
_r.replay_level.argtypes=[ctypes.c_char_p,ctypes.c_long]+[ctypes.c_int]*4+[_d,ctypes.POINTER(_d)]
def rep_level(x,kd,n,m,g,z=.99):
    """mean age, delivery and the age not exceeded for a share z of the time"""
    o=(_d*3)(); _r.replay_level(np.ascontiguousarray(x,np.uint8).tobytes(),len(x),kd,n,m,g,z,o); return o[0],o[1],o[2]
def flat(X): return np.ascontiguousarray(X).reshape(-1).astype(np.uint8)
def fit(X):
    """rows = separate runs; returns loss rate and mean burst length"""
    l=1-X.astype(float); p=l.mean(); a,b=l[:,:-1],l[:,1:]; s=(a*b).sum()/max(1,a.sum()); return p,(1/(1-s) if s<1 else np.inf)
def two_state(p,B,N,rng):
    r=1/B;q=p*r/(1-p); x=np.empty(N,np.uint8); i=0; bad=rng.random()<p
    while i<N:
        L=int(rng.geometric(r if bad else q)); x[i:i+L]=0 if bad else 1; i+=L; bad=not bad
    return x
def flocklab(folder):
    """{(sender,receiver): {test number: 100-character record}}; duplicate records removed"""
    st=collections.defaultdict(dict)
    for mon in ("2019-07","2019-08","2019-09"):
        with zipfile.ZipFile(f"{folder}/{mon}_preprocessed_all.zip").open(f"{mon}/{mon}_FlockLab_sky.csv") as fh:
            for r in csv.DictReader(io.TextIOWrapper(fh,encoding="utf-8")):
                s=r.get("rcv_stream")
                if s and len(s)==100: st[r["snd_id"],r["rcv_id"]].setdefault(int(r["test_number"]),s)
    return st
