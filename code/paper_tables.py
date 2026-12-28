"""Recomputes the numbers of the model-based tables and of the packet-size figure. Writes data/tables.json and data/sweep.json, and prints a summary."""
import json, math, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from design_tool import best, exact, quantiles
SIG={"Ed25519":64,"FN-DSA-512":666,"ML-DSA-44":2420,"ML-DSA-65":3309,"ML-DSA-87":4627,"SLH-DSA-128s":7856}
SYS={"500x24":(12000,500),"100x64":(6400,100),"500x128":(64000,500)}
CH=((.05,3.),(.05,25.),(.2,1.25),(.2,3.),(.2,10.),(.2,25.))
def three(a):
    s,sg,L,p,B=a; D,N=SYS[s]; t=time.time(); return a,[best(k,D,SIG[sg],L,N,p,B,count=True) for k in ("batch","saida","hybrid")],time.time()-t
def two(a):
    s,sg,p,B,L=a; D,N=SYS[s]; return a,[best(k,D,SIG[sg],L,N,p,B) for k in ("batch","saida")]
def wrong(a):
    S,L,p,B=a; f=lambda P,b: min((best(k,12000,S,L,500,P,b) for k in ("batch","saida")),key=lambda z:z[0]); t=f(p,B)[0]; o=[]
    for fp in (.5,1,1.5):
        for fb in (.5,1,2): P=p*fp; o.append((S,L,p,B,fp,fb,100*(exact(*f(P,max(B*fb,1.000001/(1-P)))[2:6],p,B)[0]/t-1)))
    return o
if __name__=="__main__":
    out={}
    with ProcessPoolExecutor(2) as e:
        R=list(e.map(three,[(s,g,L,p,B) for s in ("500x24","100x64") for g in ("ML-DSA-44","FN-DSA-512","Ed25519") for L in (256,1024,1400) for p,B in CH])); out["schemes"]=R
        out["sweep"]=list(e.map(two,[(s,g,p,B,L) for s in ("500x24","100x64") for g in list(SIG)[:5] for p,B in ((.05,3.),(.2,3.),(.2,25.)) for L in range(256,1473,64)],chunksize=4)); out["sweep"]+=[]
        out["wrong"]=sum(e.map(wrong,[(S,L,p,B) for S,L in ((2420,1024),(2420,256),(3309,1024)) for p,B in ((.05,3.),(.05,25.),(.2,3.),(.2,10.),(.2,25.))]),[])
    for a,r,t in R: print(*a,*["%.2f %s"%(x[0],"/".join(map(str,x[2:6]))) for x in r],"%+.1f%%"%(100*(r[1][0]/r[0][0]-1)))
    h=[(a,100*(1-r[2][0]/min(r[0][0],r[1][0]))) for a,r,_ in R]; print("hybrid better than both:",[(x,round(v,1)) for x,v in h if v>.05],"of",len(h))
    c=[(x[6],a) for a,r,_ in R for x in r[:2]]; print("layouts evaluated",min(c)[0],max(c))
    q=[]
    for s,(D,N) in SYS.items():
        for sg,S in SIG.items():
            for p,B in ((.05,3.),(.2,3.),(.2,25.)): g=min(N,max(1,round(math.sqrt(2*D/S)))); q.append((sg,100*(best("batch",D,S,1024,N,p,B,g=g)[0]/best("batch",D,S,1024,N,p,B)[0]-1)))
    for sg in SIG: v=[x for k,x in q if k==sg]; print("square-root rule",sg,"median %.1f max %.1f"%(np.median(v),max(v)))
    v=np.array([x[6] for x in out["wrong"]]); print("wrong estimates",len(v),np.median(v),np.percentile(v,90),v.max(),sorted(out["wrong"],key=lambda x:-x[6])[:4])
    b={}
    for p,B in ((.2,3.),(.2,25.)):
        k=math.ceil((24+2420)/1024); J=dict(one=min((exact(k,n,k,500,p,B)+(k,n,k,500) for n in range(k,13))))
        for n,kw in (("batch g=1",dict(g=1)),("batch",{}),("saida",{}),("merkle",{}))+((("batch 90%",dict(eta=.9)),("hybrid 90%",dict(eta=.9)),("batch 99%",dict(eta=.99))) if B<5 else ()): J[n]=best(n.split()[0],12000,2420,1024,500,p,B,**kw)
        for g,S in (("FN-DSA-512",666),("Ed25519",64)): J[g+" batch"]=best("batch",12000,S,1024,500,p,B); J[g+" saida"]=best("saida",12000,S,1024,500,p,B)
        J["none"]=best("batch",12000,0,1024,500,p,B)
        for n in ("batch","saida","hybrid"): J["p99 "+n]=best(n,12000,2420,1024,500,p,B,goal="level"); J["p99 FN "+n]=best(n,12000,666,1024,500,p,B,goal="level")
        for n,x in J.items(): m,z=quantiles(*x[2:6],p,B); d=exact(*x[2:6],p,B); print(p,B,n,x[2:6],"mean %.2f median %.1f p95 %.1f p99 %.1f delivery %.3f"%(m,z[0],z[1],z[2],d[1])); b[f"{B} {n}"]=(x[2:6],m,z,d[1])
    out["baselines"]=b; json.dump(out,open("data/tables.json","w"))
    json.dump([[a[0],a[1],a[2],a[3],a[4],list(r[0]),list(r[1])] for a,r in out["sweep"]],open("data/sweep.json","w"))
    for s in ("500x24","100x64"):
        for sg in list(SIG)[:5]:
            for p,B in ((.05,3.),(.2,3.),(.2,25.)): z=[(a[4],100*(r[1][0]/r[0][0]-1)) for a,r in out["sweep"] if a[:4]==(s,sg,p,B)]; w=[l for l,v in z if v<-.05]; print("sweep",s,sg,p,B,"first SAIDA win",w[:1],"wins",len(w),"min %.1f max %.1f"%(min(v for _,v in z),max(v for _,v in z)))
