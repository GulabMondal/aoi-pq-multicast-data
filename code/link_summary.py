"""Prints the numbers of the sections on recorded losses from data/real_links.json and data/real_groups.json."""
import json
import numpy as np
R=json.load(open("data/real_links.json")); G=json.load(open("data/real_groups.json")); rng=np.random.default_rng(5)
sg=lambda z:np.where(abs(z)<=.5,0,np.sign(z)); snd=np.array([r["sender"] for r in R]); u=np.unique(snd)
def ci(v,s=snd):
    k=np.isfinite(v)&(abs(v)<1e8); v,s=v[k],s[k]; b=[np.median(np.concatenate([v[s==a] for a in rng.choice(u,len(u)) if (s==a).any()])) for _ in range(4000)]; return "median %.1f [%.1f, %.1f] range %.1f..%.1f n=%d"%((np.median(v),)+tuple(np.percentile(b,[2.5,97.5]))+(v.min(),v.max(),len(v)))
for sp in ("odd/even","in time"):
    print("==",sp)
    for n in R[0][sp]["set"]:
        a=np.array([r[sp]["set"][n] for r in R]); r=100*(a[:,1,0]/a[:,0,0]-1); q=100*(a[:,1,1]/a[:,0,1]-1); print(n,ci(r),"| model right",(sg(r)==sg(q)).sum(),"| SAIDA fresher",(sg(r)<0).sum(),"batch",(sg(r)>0).sum(),"tie",(sg(r)==0).sum())
    a=np.array([r[sp]["six"] for r in R]); r=100*(a[:,1,0]/a[:,0,0]-1); pr=lambda j:(sg(r)==sg(100*(a[:,1,j]/a[:,0,j]-1))).sum()
    print("20 for 13:",ci(r),"helps",(sg(r)<0).sum(),"hurts",(sg(r)>0).sum(),"tie",(sg(r)==0).sum(),"right: two-state",pr(1),"independent",pr(2),"four-state",pr(3)); 
    pick=lambda j:np.where(a[:,1,j]<a[:,0,j],a[:,1,0],a[:,0,0])/a[:,:2,0].min(1)-1; print("  loss in age by choice, percent: two-state mean %.2f max %.1f, always 20: mean %.2f max %.1f, always 13: mean %.2f max %.1f"%(100*pick(1).mean(),100*pick(1).max(),100*(a[:,1,0]/a[:,:2,0].min(1)-1).mean(),100*(a[:,1,0]/a[:,:2,0].min(1)-1).max(),100*(a[:,0,0]/a[:,:2,0].min(1)-1).mean(),100*(a[:,0,0]/a[:,:2,0].min(1)-1).max()))
    for j,n in ((2,"independent"),(1,"two-state"),(3,"four-state")): e=100*(a[:,:,j]/a[:,:,0]-1); print("mean age error",n,"median %.1f within10 %.0f%% low %.0f%%"%(np.median(abs(e)),100*(abs(e)<10).mean(),100*(e<0).mean()))
    for j,n in ((5,"two-state"),(6,"four-state")): e=100*(a[:,:,j]/a[:,:,4]-1); print("A99 error",n,"median %.1f within10 %.0f%% low %.0f%%"%(np.median(abs(e)),100*(abs(e)<10).mean(),100*(e<0).mean()))
    P=np.array([[x[3:5] for x in r[sp]["p99"]] for r in R]); q=lambda i,j,k:100*(P[:,i,k]/P[:,j,k]-1)
    print("A99: SAIDA vs batch, both for mean:",ci(q(2,0,1)),"SAIDA lower",(q(2,0,1)<-.5).sum()); print("SAIDA for A99 vs SAIDA for mean: A99",ci(q(3,2,1)),"mean",ci(q(3,2,0))); print("batch for A99 vs batch for mean: A99",ci(q(1,0,1)),"mean",ci(q(1,0,0))); print("SAIDA vs batch, both for A99:",ci(q(3,1,1)),"SAIDA lower",(q(3,1,1)<-.5).sum(),"batch",(q(3,1,1)>.5).sum()); z=np.array([r['silent'] for r in R])<.001; e=100*(a[:,:,1]/a[:,:,0]-1); f=100*(a[:,:,3]/a[:,:,0]-1); print('links without outages',z.sum(),'two-state %.1f four-state %.1f others %.1f %.1f'%tuple(np.median(abs(x)) for x in (e[z],f[z],e[~z],f[~z])))
print("== groups",len(G))
for k in G[0]: a=np.array([g[k]["measured"] for g in G]); p=np.array([g[k]["predicted"] for g in G]); r=100*(a[:,1]/a[:,0]-1); q=100*(p[:,1]/p[:,0]-1); o=np.array([g[k]["own"] for g in G]); sh=100*(a[np.arange(len(G)),p.argmin(1)]/o-1); print(k,"median %.1f range %.1f..%.1f"%(np.median(r),r.min(),r.max()),"right",(sg(r)==sg(q)).sum(),"SAIDA fresher",(sg(r)<0).sum(),"batch",(sg(r)>0).sum(),"| shared vs own median %.1f max %.1f"%(np.median(sh),sh.max()))
