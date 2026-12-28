"""Checks of the formulas against simulation and against each other. Writes validation_*.csv, table3_*.csv, tesla_reference.csv and grouping_rule.csv to ../data. Takes a few minutes."""
import csv, ctypes, math, os, subprocess, tempfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from common import exact, best, quantiles, rep_level, two_state
from design_tool import long_burst, _l
H=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(H,"..","data"); d=ctypes.c_double; I=ctypes.c_int; Lg=ctypes.c_long; PD=ctypes.POINTER(d)
so=os.path.join(tempfile.mkdtemp(),"sim.so"); subprocess.run(["gcc","-O3","-march=native","-shared","-fPIC","-o",so,os.path.join(H,"freshness_simulator.c"),"-lm"],check=True); S=ctypes.CDLL(so)
S.sim.argtypes=[I,I,I,I,Lg,d,d,Lg,ctypes.c_uint64,PD]; S.tesla.argtypes=[I,I,d,d,Lg,ctypes.c_uint64,PD]
def save(name,head,rows):
    with open(os.path.join(OUT,name),"w",newline="") as f: w=csv.writer(f); w.writerow(head); w.writerows(rows)
def sim(a): o=(d*2)(); S.sim(1,*a,o); return o[0],o[1]
def case(a):
    j,kd,n,m,g,p,B=a; v=np.array([sim((kd,n,m,n*(g-1),p,B,int(1.2e7/n),10**7+100003*(20*j+i))) for i in range(20)]); return v.mean(0),v.std(0,ddof=1)/20**.5
def independent(kd,n,m,g,p,B):
    """mean age when the loss law inside a block is kept but the blocks are independent (Theorem 2)"""
    o=(d*2)(); _l.age(kd,n,m,1e7,p,B,o); ps=o[1]; return n*g*(1/ps-.5)+o[0]-(1e7+n)*(1/ps-.5)
if __name__=="__main__":
    rng=np.random.default_rng(2027); C=[]
    for j in range(80):
        p=float(rng.choice([.02,.05,.1,.2,.35])); B=float(rng.choice([2,3,6,10,25,60])); g=int(rng.integers(1,8)); kd=int(rng.integers(2,25)); n=kd+int(rng.integers(0,kd+1)); m=int(rng.integers(1,n+1)); C.append((j,kd,n,m,g,p,B))
    with ProcessPoolExecutor(2) as e: R=list(e.map(case,C))
    rows=[c[1:]+(exact(*c[1:])[0],r[0][0],r[1][0],100*(exact(*c[1:])[0]/r[0][0]-1),exact(*c[1:])[1],r[0][1]) for c,r in zip(C,R)]
    save("validation_simulation.csv",["data_packets","packets_sent","packets_to_verify","groups","loss","mean_burst","exact_age","simulated_age","simulated_age_standard_error","difference_percent","exact_delivery","simulated_delivery"],rows); print("simulation: cases",len(rows),"largest difference %.3f%%"%max(abs(r[9]) for r in rows),flush=True)
    rows=[]
    for p in (.01,.05,.2,.4,.6,.8):
        for B in (1.05,1.3,2,3,6,12,30,100):
            q=p/B/(1-p)
            if q>1 or q+1/B>1: continue
            for k in (1,2,5,12):
                for n in (k,k+1,2*k):
                    for g in (1,2,5): rows.append((k,n,g,p,B,exact(k,n,k,g,p,B)[0],independent(k,n,k,g,p,B)))
    save("validation_independent_blocks.csv",["data_packets","packets_sent","groups","loss","mean_burst","exact_age","independent_block_age"],rows); print("Theorem 2: cases",len(rows),"violations",sum(r[5]-r[6]<-1e-5*r[5] for r in rows),flush=True)
    rng=np.random.default_rng(5); rows=[]
    for _ in range(300):
        p=float(rng.uniform(.01,.8)); g=int(rng.integers(1,7)); kd=int(rng.integers(1,20))
        if rng.random()<.5: n=kd+int(rng.integers(0,kd+1)); m=kd
        else: n=kd; m=int(rng.integers(1,n+1))
        a=exact(kd,n,m,g,p,1e6)[0]-p*1e6; l=long_burst(kd,n,m,g,p); rows.append((kd,n,m,g,p,1e6,a,l,100*(a/l-1)))
    save("validation_long_burst.csv",["data_packets","packets_sent","packets_to_verify","groups","loss","mean_burst","exact_age_minus_loss_times_burst","limit_theorem_3","difference_percent"],rows); print("Theorem 3: cases",len(rows),"largest difference %.4f%%"%max(abs(r[8]) for r in rows),flush=True)
    rng=np.random.default_rng(400); rows=[]
    for _ in range(400):
        kd=int(rng.integers(1,14)); n=kd+int(rng.integers(0,8)); m=int(rng.integers(1,n+1)); g=int(rng.integers(1,6)); p=float(rng.uniform(.01,.4)); B=float(rng.uniform(1/(1-p),40)); a=exact(kd,n,m,g,p,B)[0]; b=quantiles(kd,n,m,g,p,B)[0]; rows.append((kd,n,m,g,p,B,a,b,b/a-1))
    save("validation_distribution.csv",["data_packets","packets_sent","packets_to_verify","groups","loss","mean_burst","mean_from_theorem_1","mean_from_proposition_1","relative_difference"],rows); print("Proposition 1: cases",len(rows),"largest relative difference %.1e"%max(abs(r[8]) for r in rows),flush=True)
    rows=[]; rng=np.random.default_rng(99)
    for p,B in ((.2,3.),(.2,25.)):
        x=[two_state(p,B,20000000,rng) for _ in range(3)]
        for q in ((9,15,9,2),(11,11,6,2),(15,33,14,1)): v=[rep_level(y,*q)[2] for y in x]; a=quantiles(*q,p,B)[1][2]; rows.append((*q,p,B,a,np.mean(v),100*(a/np.mean(v)-1)))
    save("validation_a99.csv",["data_packets","packets_sent","packets_to_verify","groups","loss","mean_burst","exact_a99","simulated_a99","difference_percent"],rows); print("A99: cases",len(rows),"largest difference %.2f%%"%max(abs(r[8]) for r in rows),flush=True)
    grid=[1+.25*i for i in range(36)]+list(range(10,60))+list(range(60,201,10)); rows=[]
    for p in (.05,.1,.2,.3):
        for k in (5,9,13,20,30):
            z=[B for B in grid if B>=1/(1-p) and min(exact(k,n,k,1,p,float(B))[0] for n in range(k+1,3*k+1))<exact(k,k,k,1,p,float(B))[0]]; rows.append((p,k,max(z) if z else ""))
    save("table3_longest_useful_burst.csv",["loss","data_packets","longest_mean_burst_where_redundancy_helps"],rows); print("Table 3:",[r[2] for r in rows],flush=True)
    rows=[]
    for p in (.02,.05,.1,.2,.3,.4):
        for g in (1,3):
            for k in (3,5,9,13,20,30):
                h=[min(exact(k,n,k,g,p,float(B))[0] for n in range(k+1,3*k+1))<exact(k,k,k,g,p,float(B))[0] for B in grid if B>=1/(1-p)]; rows.append((p,g,k,sum(a!=b for a,b in zip(h,h[1:])),int(h[0]),int(h[-1])))
    save("validation_single_switch.csv",["loss","groups","data_packets","changes_of_answer","redundancy_helps_at_shortest_burst","redundancy_helps_at_burst_200"],rows); print("Corollary 1: combinations",len(rows),"most changes of answer",max(r[3] for r in rows),flush=True)
    rows=[]
    for B in (3.,25.):
        for s in range(20): o=(d*2)(); S.tesla(13,1,.2,B,5000000,s,o); rows.append((.2,B,s,o[0],o[1]))
    save("tesla_reference.csv",["loss","mean_burst","seed","simulated_age","simulated_delivery"],rows); print("TESLA:",[round(np.mean([r[3] for r in rows if r[1]==B]),2) for B in (3.,25.)],flush=True)
    rows=[]
    for s,(D,N) in {"500x24":(12000,500),"100x64":(6400,100),"500x128":(64000,500)}.items():
        for sg,b in {"Ed25519":64,"FN-DSA-512":666,"ML-DSA-44":2420,"ML-DSA-65":3309,"ML-DSA-87":4627,"SLH-DSA-128s":7856}.items():
            for p,B in ((.05,3.),(.2,3.),(.2,25.)): g=min(N,max(1,round(math.sqrt(2*D/b)))); a=best("batch",D,b,1024,N,p,B,g=g); o=best("batch",D,b,1024,N,p,B); rows.append((s,sg,p,B,g,a[0],o[5],o[0],100*(a[0]/o[0]-1)))
    save("grouping_rule.csv",["system","signature","loss","mean_burst","groups_by_rule","age_with_rule","best_groups","best_age","excess_percent"],rows)
    for sg in ("Ed25519","FN-DSA-512","ML-DSA-44","ML-DSA-65","ML-DSA-87","SLH-DSA-128s"): v=[r[8] for r in rows if r[1]==sg]; print("grouping rule",sg,"median %.1f max %.1f"%(np.median(v),max(v)),flush=True)
