"""Exact mean and percentiles of the Age of Information and a complete design search for signed multicast over a two-state (bursty) loss channel.
Needs exact_age.c, age_distribution.c and design_search.c beside it and gcc. Age is in packet slots. kd = data packets, n = packets sent, m = packets needed to verify, g = groups.
Coded batch: m = kd. SAIDA: kd = n. Hybrid: any kd <= n."""
import ctypes, math, os, subprocess, tempfile
import numpy as np
_h=os.path.dirname(os.path.abspath(__file__)); _so=os.path.join(tempfile.mkdtemp(),"exact.so")
subprocess.run(["gcc","-O3","-march=native","-shared","-fPIC","-o",_so,os.path.join(_h,"exact_age.c"),"-lm"],check=True)
_l=ctypes.CDLL(_so); _d=ctypes.c_double; _i=ctypes.c_int; _l.age.argtypes=[_i,_i,_i,_d,_d,_d,ctypes.POINTER(_d)]
HASH=32
def exact(kd,n,m,g,p,B):
    """(mean age, delivery probability); p = loss rate, B = mean burst length in packets"""
    o=(_d*2)(); _l.age(kd,n,m,float(n*(g-1)),p,B,o); return o[0],o[1]
def mean_wait(kd,m): return m if m>=kd else (m*m+(kd*(kd+1)-m*(m+1))/2)/kd
def lower(kd,n,m,g,p,B): return n*g/2+mean_wait(kd,m)+p*(B-1)          # Lemma: never above the exact age
def recovery(kd,n,m,g):
    """mean slots from the end of a long burst to the next verified reading (SAIDA or coded batch)"""
    C=n*g; r=[]
    for i in ([1] if m==kd else range(1,kd+1)):
        if m==kd: w=[kd if u<=n-kd else C-u+kd for u in range(C)]
        else: v=max(i,m); c=min(i,n-m+1); w=[max(i,u+m)-u if u+1<=c else C-u+v for u in range(C)]
        r.append(np.mean(w))
    return float(np.mean(r))
def long_burst(kd,n,m,g,p): return n*g/2+mean_wait(kd,m)+p/(1-p)*(recovery(kd,n,m,g)-1)   # limit of age - p*B
_t=os.path.join(tempfile.mkdtemp(),"search.so")
subprocess.run(["gcc","-O3","-march=native","-shared","-fPIC","-I",_h,"-o",_t,os.path.join(_h,"design_search.c"),"-lm"],check=True); _P=ctypes.POINTER(_d)
def _lib():
    """a private copy of the search library, so that threads do not share its buffer"""
    import shutil; c=os.path.join(tempfile.mkdtemp(),"s.so"); shutil.copy(_t,c); l=ctypes.CDLL(c)
    l.search.argtypes=[_i]*5+[_i,_P,_P,_i,_d,_d,_i,_i,_P]; l.age_quantiles.restype=_d; l.age_quantiles.argtypes=[_i,_P,_P,_i,_i,_i,_i,_i,_P,_P]; return l
import threading; _loc=threading.local()
def _get():
    if not hasattr(_loc,"l"): _loc.l=_lib()
    return _loc.l
_arr=lambda v:(_d*len(v))(*[float(x) for x in v])
SCHEME={"batch":0,"saida":1,"hybrid":2,"merkle":3}
def best(scheme,D,S,L,N,p,B,goal="mean",level=.99,eta=0.,g=0,nmax=4000,count=False):
    """best layout: (value, delivery, kd, n, m, g). D, S, L = data per round, signature, packet bytes; N = readings, never split across packets of SAIDA.
    p and B may be lists, one entry per receiver. goal: "mean", "worst" (mean age of the worst receiver) or "level" (age not exceeded for a share level of the time)."""
    p=np.atleast_1d(p); B=np.atleast_1d(B); o=(_d*7)(); assert D%N==0
    if not _get().search(SCHEME[scheme],N,D//N,S,L,len(p),_arr(p),_arr(B),{"mean":0,"worst":1,"level":2}[goal],level,eta,g,nmax,o): return None
    r=(o[0],o[1])+tuple(int(o[i]) for i in (2,3,4,5)); return r+(int(o[6]),) if count else r
def quantiles(kd,n,m,g,p,B,levels=(.5,.95,.99),P=None,e=None):
    """(mean age, [age at each level]) from the exact distribution; give P and e for a channel with more states"""
    if P is None: r=1/B; q=p*r/(1-p); P=[[1-q,q],[r,1-r]]; e=[0,1]
    P=np.asarray(P,float); o=(_d*len(levels))(); a=_get().age_quantiles(len(e),_arr(P.ravel()),_arr(e),kd,n,m,g,len(levels),_arr(levels),o); return a,list(o)
