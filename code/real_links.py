"""Tests on recorded 802.15.4 losses (FlockLab, Zenodo 10.5281/zenodo.3731498): fit and design on one part of the tests, measure on the other.
Usage: python real_links.py FOLDER_WITH_THE_THREE_MONTHLY_ZIP_FILES      Writes data/real_links.json and data/real_groups.json."""
import ctypes, json, os, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from common import exact, best, quantiles, rep, rep_level, flat, fit, flocklab
d=ctypes.c_double; PD=ctypes.POINTER(d); here=os.path.dirname(os.path.abspath(__file__)); so=os.path.join(tempfile.mkdtemp(),"hmm.so")
subprocess.run(["gcc","-O3","-march=native","-shared","-fPIC","-o",so,os.path.join(here,"exact_age_multistate.c"),"-lm"],check=True); H=ctypes.CDLL(so)
H.fit_hmm.argtypes=[ctypes.c_int,ctypes.c_char_p,ctypes.c_long,PD,PD,ctypes.c_int]; H.fit_hmm.restype=d
def four_state(x):
    p=1-x.mean(); P=np.array([[.985,.01,.004,.001],[.5,.45,.04,.01],[.01,.01,.975,.005],[.005,.005,.01,.98]]); e=np.array([p*.2,.9,min(.6,p*3+.1),.97])
    H.fit_hmm(4,x.tobytes(),len(x),P.ctypes.data_as(PD),e.ctypes.data_as(PD),120); return P,e
def channel(X): p,B=fit(X); p=max(p,1e-4); b=1.000001/(1-p); return p,(max(B,b) if np.isfinite(B) else b)
SIX=[(13,13,13,1),(13,20,13,1),(9,15,9,2),(11,11,6,2),(7,7,6,3),(5,5,5,5)]
SET=(("ML-DSA-44 256",2420,256),("ML-DSA-44 1024",2420,1024),("ML-DSA-44 1400",2420,1400),("FN-DSA-512 1024",666,1024),("Ed25519 1024",64,1024))
def one(X):
    h=len(X)//2; out={}
    for split,tr,te in (("odd/even",X[0::2],X[1::2]),("in time",X[:h],X[h:])):
        p,B=channel(tr); x=flat(te); P,e=four_state(flat(tr)); o=dict(p=p,B=B,six=[],set={})
        for q in SIX:
            a,b=rep(x,*q)[0],rep_level(x,*q)[2]; m,z=quantiles(*q,p,B,levels=(.99,)); m4,z4=quantiles(*q,p,B,levels=(.99,),P=P,e=e); o["six"].append((a,m,exact(*q,p,1.000001/(1-p))[0],m4,b,z[0],z4[0]))
        for n,S,L in SET:
            r=[best(k,12000,S,L,500,p,B) for k in ("batch","saida")]; o["set"][n]=[(rep(x,*y[2:6])[0],y[0]) for y in r]
        r=[]
        for k in ("batch","saida"):
            for goal in ("mean","level"): y=best(k,12000,2420,1024,500,p,B,goal=goal); a=rep_level(x,*y[2:6]); r.append((k,goal,y[2:6],a[0],a[2]))
        o["p99"]=r; out[split]=o
    out["silent"]=float((X.sum(1)==0).mean()); return out
def group(X):
    ch=[channel(x[0::2]) for x in X]; te=[flat(x[1::2]) for x in X]; p,B=zip(*ch); o={}
    for n,S,L in SET[1:4]:
        own=[min((best(k,12000,S,L,500,*c) for k in ("batch","saida")),key=lambda z:z[0]) for c in ch]; own=[rep(x,*y[2:6])[0] for x,y in zip(te,own)]
        for goal,f in (("mean",np.mean),("worst",np.max)):
            r=[best(k,12000,S,L,500,p,B,goal=goal) for k in ("batch","saida")]; m=[float(f([rep(x,*y[2:6])[0] for x in te])) for y in r]
            o[n+" "+goal]=dict(measured=m,predicted=[y[0] for y in r],own=float(f(own)))
    return o
if __name__=="__main__":
    st=flocklab(sys.argv[1]); A=lambda v,t:np.frombuffer("".join(v[i] for i in t).encode(),np.uint8).reshape(-1,100)-48
    links={k:A(v,sorted(v)) for k,v in st.items() if len(v)>=500}; links={k:x for k,x in links.items() if .01<=1-x.mean()<=.4}; print(len(links),"links,",sum(x.size for x in links.values()),"packets",flush=True)
    G=[]
    for snd in sorted({k[0] for k in st},key=int):
        R={r:v for (s,r),v in st.items() if s==snd and len(v)>=500 and 1-np.mean([a.count("1") for a in v.values()])/100<=.4}
        if len(R)<3: continue
        com=sorted(set.intersection(*[set(v) for v in R.values()]))
        if len(com)>=300: G.append([A(v,com) for v in R.values()])
    with ProcessPoolExecutor(2) as e:
        json.dump(list(e.map(group,G)),open("data/real_groups.json","w")); print("groups done",flush=True)
        R=list(e.map(one,links.values())); json.dump([dict(r,sender=k[0],receiver=k[1]) for k,r in zip(links,R)],open("data/real_links.json","w")); print("links done",flush=True)
