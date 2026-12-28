"""Runs the prototype over generated losses, and with altered packets. Writes prototype_runs.csv and prototype_tampering.csv to ../data. Add --timing to measure times on your own machine (printed only)."""
import csv, os, sys, time
import numpy as np
from cryptography.exceptions import InvalidSignature
from common import two_state
from prototype import Batch, Saida, keypair
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","data"); DG=6000
def save(name,head,rows):
    with open(os.path.join(OUT,name),"w",newline="") as f: w=csv.writer(f); w.writerow(head); w.writerows(rows)
def run(S,n,g,x):
    C=n*g; cyc=len(x)//C; last={}; area=tot=0.; bad=0
    for c in range(cyc):
        q=os.urandom(DG); P=S.send(c,q); a=[t for t in range(n) if x[c*C+t]]
        for j,rel in S.recv(c,[(t,P[t]) for t in a]):
            v=a[j]+1
            if isinstance(rel,tuple): i=rel[0]; bad+=rel[1]!=q.ljust(S.cap*S.n,b"\0")[i*S.cap:(i+1)*S.cap]
            else: i=0; bad+=rel!=q
            Z=c*C+v
            if i in last: Y=Z-last[i][0]; area+=last[i][1]*Y+Y*Y/2; tot+=Y
            last[i]=(Z,v)
    return area/tot,cyc,bad
if __name__=="__main__":
    sk,vk=keypair("ML-DSA-44"); Bt=Batch(sk,vk,DG,2420,9,15,1024); Sa=Saida(sk,vk,DG,2420,11,6,1024); rng=np.random.default_rng(11); rows=[]
    for lab,S,n in (("coded batch",Bt,15),("SAIDA",Sa,11)):
        r=[run(S,n,2,two_state(.2,3.,n*2*2000,rng)) for _ in range(20)]; rows+=[(lab,i+1)+z for i,z in enumerate(r)]; v=np.array([z[0] for z in r]); print(lab,"age %.2f +- %.2f"%(v.mean(),2.093*v.std(ddof=1)/20**.5),"groups",sum(z[1] for z in r),"wrong releases",sum(z[2] for z in r),flush=True)
    save("prototype_runs.csv",["scheme","run","measured_age_slots","groups_sent","wrong_releases"],rows)
    dat=os.urandom(DG); pb,ps=Bt.send(1,dat),Sa.send(1,dat); rej=drop=0
    for t in range(500):
        y=bytearray(pb[7]); y[t%1024]^=1
        try: Bt.recv(1,[(i,bytes(y) if i==7 else pb[i]) for i in range(6,15)])
        except InvalidSignature: rej+=1
        y=bytearray(ps[9]); y[t%Sa.cap]^=1; o=Sa.recv(1,[(i,bytes(y) if i==9 else ps[i]) for i in range(5,11)]); drop+=all(z[1][0]!=9 for z in o) and len(o)==5
    try: Bt.recv(2,[(i,pb[i]) for i in range(6,15)]); rp=0
    except InvalidSignature: rp=1
    rows=[("coded batch, one altered packet","batch rejected",rej,500),("SAIDA, one altered packet","altered packet dropped and the others kept",drop,500),("coded batch replayed under another group number","batch rejected",rp,1)]; save("prototype_tampering.csv",["test","expected_result","times_observed","trials"],rows); print(rows)
    if "--timing" in sys.argv:
        for nm in ("Ed25519","ML-DSA-44","ML-DSA-65","ML-DSA-87"):
            s,k=keypair(nm); msg=os.urandom(6000); sg=s.sign(msg)
            for w,f in (("sign",lambda:s.sign(msg)),("verify",lambda:k.verify(sg,msg))):
                [f() for _ in range(100)]; v=[]
                for _ in range(3000): a=time.perf_counter_ns(); f(); v.append((time.perf_counter_ns()-a)/1e3)
                print(nm,w,"median %.1f us, 95th percentile %.1f us"%(np.median(v),np.percentile(v,95)))
