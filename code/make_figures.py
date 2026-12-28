"""Draws every figure of the paper from data/*.json and the exact formula. Run from the folder that holds design_tool.py."""
import json, os, sys, ctypes, subprocess, tempfile
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
import math
from design_tool import exact, long_burst, quantiles, best
from common import rep, two_state
plt.rcParams.update({"font.family":"serif","font.serif":["STIXGeneral","DejaVu Serif"],"mathtext.fontset":"stix","font.size":8,"axes.labelsize":8,"axes.titlesize":8,"xtick.labelsize":7,"ytick.labelsize":7,"legend.fontsize":7,"legend.frameon":False,"axes.spines.top":False,"axes.spines.right":False,"axes.linewidth":.7,"lines.linewidth":1.3,"pdf.fonttype":42,"savefig.dpi":400,"savefig.bbox":"tight","savefig.pad_inches":.02})
OUT="paper/figures/"; BL,OR,GR,GN="#0072B2","#B34700","#6B6B6B","#00735C"
J=lambda f: json.load(open("data/"+f)); T2=lambda s,a: a.set_title(s,loc="left")
def box(a,x,y,w,h,t,fc="white",fs=7,ec="black",**k): a.add_patch(Rectangle((x,y),w,h,fc=fc,ec=ec,lw=.7)); a.text(x+w/2,y+h/2,t,ha="center",va="center",fontsize=fs,**k)
def arr(a,p,q,**k): a.add_patch(FancyArrowPatch(p,q,arrowstyle="-|>",mutation_scale=7,lw=.8,color="black",shrinkA=0,shrinkB=0,**k))
def fig_system():
    f,a=plt.subplots(figsize=(7.1,2.45)); a.set_xlim(0,100); a.set_ylim(0,36); a.axis("off"); a.set_position([0,0,1,1])
    a.text(0,34,"(a) System",fontsize=8,va="center"); a.text(47,34,"(b) One group on the air",fontsize=8,va="center")
    for i,y in enumerate((26,20.5,11)): box(a,0,y,7.5,4,["Sensor 1","Sensor 2","Sensor $N$"][i],fs=7)
    a.text(3.75,17.9,"...",ha="center",va="center",fontsize=9)
    box(a,12,11,11,19,"Gateway\n\nsample,\nsplit into $g$\ngroups, sign,\ncode",fc="#E3EEF6",fs=7)
    for y in (28,22.5,13): arr(a,(7.5,y),(12,y))
    arr(a,(23,20.5),(30.2,20.5)); a.text(26.4,24.3,"bursty\nmulticast",ha="center",va="center",fontsize=7)
    for i,y in enumerate((26,20.5,11)): box(a,33,y,9.5,4,["Receiver 1","Receiver 2","Receiver $M$"][i],fc="#F9ECE2",fs=7); arr(a,(30.2,20.5),(33,y+2))
    a.text(37.75,17.9,"...",ha="center",va="center",fontsize=9)
    a.text(0,5.5,"A reading counts as received only once its\nsignature has been checked.",fontsize=7,va="center")
    x0,w=60,5.6
    a.text(47,27,"Coded batch",fontsize=7.5,va="center"); a.text(47,23.8,"any $k$ of $n$",fontsize=7,va="center",color=GR)
    for i in range(7): box(a,x0+i*w,23,w-.5,6,"",fc="#0072B2" if i<4 else "#BFD9EA"); 
    a.text(x0+2*w-.25,20.9,"data and signature",ha="center",va="center",fontsize=7); a.text(x0+5.5*w-.25,20.9,"parity",ha="center",va="center",fontsize=7)
    a.text(47,14.5,"SAIDA",fontsize=7.5,va="center"); a.text(47,11.3,"own packet and\nany $m$ of $n$",fontsize=7,va="center",color=GR) if False else a.text(47,10.6,"its own packet\nand any $m$ of $n$",fontsize=7,va="center",color=GR)
    for i in range(7): box(a,x0+i*w,12.6,w-.5,5,"data",fc="#0072B2",fs=7,color="white"); box(a,x0+i*w,9.2,w-.5,3.4,"",fc="#E8B98F")
    a.text(x0+3.5*w-.25,6.7,"coded hashes and signature, one share in each packet",ha="center",va="center",fontsize=7)
    arr(a,(x0,2.6),(x0+7*w,2.6)); a.text(x0+3.5*w,.6,"time (one packet per slot)",ha="center",va="center",fontsize=7); return f
def fig_validation():
    f,(a,b)=plt.subplots(1,2,figsize=(7.1,2.3),layout="constrained"); rng=np.random.default_rng(1); Bs=np.geomspace(1.3,100,60)
    for q,c,ls,mk,l in (((9,15,9,2),OR,"--","s","Coded batch, 9 of 15"),((5,5,5,5),GN,"-.","^","Coded batch, 5 of 5"),((11,11,6,2),BL,"-","o","SAIDA, 6 of 11")):
        a.plot(Bs,[exact(*q,.2,x)[0] for x in Bs],ls,color=c,label=l)
        for x in (1.5,3,6,12,25,50): v=np.array([rep(two_state(.2,x,300000,rng),*q)[0] for _ in range(12)]); a.errorbar(x,v.mean(),2.2*v.std(ddof=1)/12**.5,fmt=mk,color=c,ms=3.8,mfc="white",lw=.9)
    a.set_xscale("log"); a.set_xticks([1.5,3,6,12,25,50,100]); a.set_xticklabels(["1.5","3","6","12","25","50","100"]); a.minorticks_off(); a.set_xlabel("Mean burst length $B$ (packets)"); a.set_ylabel("Mean age (slots)"); a.legend(loc="upper center",bbox_to_anchor=(.42,1.02)); T2("(a) Exact age and simulation",a)
    Bl=np.geomspace(1.3,3000,80)
    for q,c,ls,l in (((13,20,13,1),OR,"--","13 of 20"),((13,13,13,1),BL,"-","13 of 13")):
        b.plot(Bl,[exact(*q,.2,x)[0]-.2*x for x in Bl],ls,color=c,label=l); b.axhline(long_burst(*q,.2),color=c,lw=.8,ls=":")
    b.set_xscale("log"); b.set_ylim(20,60); b.set_xlabel("Mean burst length $B$ (packets)"); b.set_ylabel("Mean age $-\\,pB$ (slots)"); b.legend(loc="upper right"); T2("(b) Approach to the long-burst limit",b); return f
def fig_redundancy():
    f,(a,b)=plt.subplots(1,2,figsize=(7.1,2.4),layout="constrained"); Bs=np.geomspace(1.25,200,90)
    for p,c,ls in ((.05,BL,"-"),(.1,GN,"-."),(.2,OR,"--")): a.plot(Bs,[100*(exact(13,20,13,1,p,x)[0]/exact(13,13,13,1,p,x)[0]-1) for x in Bs],ls,color=c,label=f"{100*p:.0f}% loss")
    a.axhline(0,color=GR,lw=.7); a.set_xscale("log"); a.set_xticks([1.25,3,10,30,100]); a.set_xticklabels(["1.25","3","10","30","100"]); a.minorticks_off(); a.set_xlabel("Mean burst length $B$ (packets)"); a.set_ylabel("Change in age (%)"); a.legend(loc="lower right"); T2("(a) Sending 20 instead of 13 packets",a)
    P=np.array([.01,.02,.05,.1,.15,.2,.25,.3,.35,.4]); Bg=np.array([1.75,2.5,3.5,5,7,10,14,20,28,40]); Z=np.array([[min(range(9,28),key=lambda n:exact(9,n,9,2,p,x)[0])-9 for x in Bg] for p in P])
    m=b.imshow(Z,origin="lower",aspect="auto",cmap="Blues",vmin=0,vmax=12)
    for i in range(len(P)):
        for j in range(len(Bg)): b.text(j,i,Z[i,j],ha="center",va="center",fontsize=7,color="white" if Z[i,j]>6 else "black")
    b.set_xticks(range(len(Bg))); b.set_xticklabels([f"{x:g}" for x in Bg]); b.set_yticks(range(len(P))); b.set_yticklabels([f"{100*p:.0f}" for p in P]); b.set_xlabel("Mean burst length $B$ (packets)"); b.set_ylabel("Loss (%)"); T2("(b) Extra packets that minimise age ($k=9$, $g=2$)",b)
    for s in b.spines.values(): s.set_visible(False)
    b.tick_params(length=0); return f
def fig_size():
    S={}; [S.setdefault((r[0],r[1],r[2],r[3]),[]).append((r[4],100*(r[6][0]/r[5][0]-1))) for r in J("sweep.json")]
    f,ax=plt.subplots(1,2,figsize=(7.1,2.35),layout="constrained",sharey=True)
    for a,B,t in ((ax[0],3.,"(a) Mean burst 3 packets"),(ax[1],25.,"(b) Mean burst 25 packets")):
        for sg,c,ls,mk in (("Ed25519",GR,":","^"),("FN-DSA-512",GN,"-.","D"),("ML-DSA-44",BL,"-","o"),("ML-DSA-87",OR,"--","s")):
            z=np.array(sorted(S["500x24",sg,.2,B])); a.plot(z[:,0],z[:,1],ls,color=c,marker=mk,ms=3,lw=1.1,label=sg)
        a.axhline(0,color=GR,lw=.7); a.set_xticks([256,512,768,1024,1280,1472]); a.set_xlabel("Packet size $L$ (bytes)"); T2(t,a)
    ax[0].set_ylabel("Change in age, coded\nbatch to SAIDA (%)"); ax[1].legend(loc="upper right",ncols=2); return f
def fig_real():
    O2,RL,O5=J("trace_results2.json"),J("real_links.json"),J("real_groups.json"); a=np.array([o["odd_even"] for o in O2]); f,ax=plt.subplots(1,3,figsize=(7.1,2.45),layout="constrained",width_ratios=[1.1,1.25,.85]); x=ax[0]
    for j,c,ls,l in ((3,BL,"-","Four-state"),(1,OR,"--","Two-state"),(2,GR,":","Independent")):
        y=np.sort(np.median(abs(100*(a[:,:,j]/a[:,:,0]-1)),axis=1)); x.plot(np.maximum(y,.05),100*np.arange(1,len(y)+1)/len(y),ls,color=c,label=l)
    x.set_xscale("log"); x.set_xticks([.1,1,10,100]); x.set_xticklabels(["0.1","1","10","100"]); x.set_xlim(.045,130); x.set_xlabel("Error in predicted age (%)"); x.set_ylabel("Links at or below (%)"); x.legend(loc="upper left",title="Loss model",title_fontsize=7); T2("(a) Predicting the age",x)
    rg=np.random.default_rng(0); x=ax[1]
    for i,k in enumerate(("ML-DSA-44 256","ML-DSA-44 1024","ML-DSA-44 1400","FN-DSA-512 1024")):
        r=np.array([100*(o["odd/even"]["set"][k][1][0]/o["odd/even"]["set"][k][0][0]-1) for o in RL]); x.scatter(i+rg.uniform(-.22,.22,len(r)),r,s=5,color=GN if i==3 else BL,alpha=.4,lw=0); x.plot([i-.32,i+.32],[np.median(r)]*2,color="black",lw=1.6)
    x.axhline(0,color=GR,lw=.7); x.set_xticks([0,1,2,3]); x.set_xticklabels(["256","1024","1400","1024"]); x.axvline(2.5,color=GR,lw=.7,ls=":"); x.set_ylim(-34,37); x.text(1,32,"ML-DSA-44",ha="center",fontsize=7); x.text(3,32,"FN-DSA",ha="center",fontsize=7); x.set_xlabel("Packet size $L$ (bytes)"); x.set_ylabel("Change in age, coded\nbatch to SAIDA (%)"); T2("(b) 176 single links",x); x=ax[2]
    for i,(k,l) in enumerate((("ML-DSA-44 1024 mean","average"),("ML-DSA-44 1024 worst","worst"))):
        r=np.array([100*(o[k]["measured"][1]/o[k]["measured"][0]-1) for o in O5]); x.scatter(i+rg.uniform(-.18,.18,len(r)),r,s=12,color=OR,alpha=.6,lw=0); x.plot([i-.3,i+.3],[np.median(r)]*2,color="black",lw=1.6)
    x.axhline(0,color=GR,lw=.7); x.set_xticks([0,1]); x.set_xticklabels(["Average\nreceiver","Worst\nreceiver"]); x.set_xlim(-.5,1.5); x.set_ylim(-34,4); T2("(c) 25 multicast groups, $L=1024$",x); return f
def fig_perc():
    f,(a,b)=plt.subplots(1,2,figsize=(7.1,2.45),layout="constrained"); p,B=.2,3.
    for q,c,ls,l in (((9,15,9,2),OR,"--","Coded batch, lowest mean"),((11,11,6,2),BL,"-","SAIDA, lowest mean"),((15,33,14,1),GN,"-.","Hybrid, lowest $A_{99}$")):
        z=np.concatenate([np.linspace(.001,.98,120),1-np.geomspace(.02,.0004,60)]); v=quantiles(*q,p,B,levels=list(z))[1]; a.plot(v,100*(1-z),ls,color=c,label=l)
    a.axhline(1,color=GR,lw=.7,ls=":"); a.set_yscale("log"); a.set_yticks([100,10,1,.1]); a.set_yticklabels(["100","10","1","0.1"]); a.minorticks_off(); a.set_ylim(.07,130); a.set_xlim(0,125); a.set_xlabel("Age (slots)"); a.set_ylabel("Time above this age (%)"); a.legend(loc="lower left"); T2("(a) Distribution of the age",a)
    D,S,L,N=12000,2420,1024,500; O={"batch":[],"saida":[]}
    for g in range(1,8):
        q=math.ceil(N/g); k=math.ceil((q*24+S)/L); O["batch"]+=[(k,n,k,g) for n in range(k,k*3+1) if n*g<=60]
        O["saida"]+=[(k,k,m,g) for k in range(1,41) for m in range(1,k+1) if k*g<=60 and L>(h:=math.ceil((32*k+S)/m)) and k*((L-h)//24)>=q]
    for s,c,mk,l in (("batch",OR,"s","Coded batch"),("saida",BL,"o","SAIDA")):
        v=np.array([(lambda r:(r[0],r[1][0]))(quantiles(*y,p,B,levels=(.99,))) for y in O[s]]); w=v[np.lexsort((v[:,1],v[:,0]))]; k=[]; m=1e9
        for x in w:
            if x[1]<m-1e-9: k.append(x); m=x[1]
        k=np.array(k); b.plot(k[:,0],k[:,1],"--" if s=="batch" else "-",color=c,lw=.9); b.plot(k[1:,0],k[1:,1],mk,color=c,mfc="white",ms=4,label=l); b.plot(k[:1,0],k[:1,1],mk,color=c,ms=5)
    b.set_xlabel("Mean age (slots)"); b.set_ylabel("$A_{99}$ (slots)"); b.legend(loc="upper right"); T2("(b) Mean age against $A_{99}$",b); return f
def graphical():
    f,a=plt.subplots(figsize=(6.6,3.3)); a.set_xlim(0,100); a.set_ylim(0,50); a.axis("off"); a.set_position([0,0,1,1]); F=10
    a.text(16,46.5,"Signed sensor data",ha="center",fontsize=F+1,weight="bold"); a.text(50,46.5,"Bursty multicast",ha="center",fontsize=F+1,weight="bold"); a.text(84,46.5,"Fresher verified data",ha="center",fontsize=F+1,weight="bold")
    box(a,3,29,26,9,"500 readings\nper round",fc="#E3EEF6",fs=F); box(a,3,14,26,9,"ML-DSA signature\n2,420 bytes",fc="#E8B98F",fs=F); a.text(16,7,"How to batch, and\nwhat to protect?",ha="center",va="center",fontsize=F)
    arr(a,(30.5,26),(35.5,26)); arr(a,(64.5,26),(69.5,26))
    lost=[0,0,1,1,1,0,0,0]
    for r,y in enumerate((31,20)):
        for i in range(8): box(a,37+i*3.3,y,2.8,6,"$\\times$" if lost[i] else "",fc="white" if lost[i] else (BL if r==0 else OR),fs=F,ec=GR)
    a.text(50,38.8,"coded batch",ha="center",fontsize=F,color=BL); a.text(50,28,"SAIDA",ha="center",va="center",fontsize=F,color=OR); a.text(50,11,"losses come in bursts, so\nextra packets can make\ndata older",ha="center",va="center",fontsize=F)
    ax=f.add_axes([.77,.33,.2,.5]); O=J("real_links.json"); m=[np.median([100*(o["odd/even"]["set"][k][1][0]/o["odd/even"]["set"][k][0][0]-1) for o in O]) for k in ("ML-DSA-44 256","ML-DSA-44 1024")]; ax.bar([0,1],m,color=[BL,OR],width=.6); ax.axhline(0,color="black",lw=.8); ax.set_xticks([]); ax.set_yticks([]); [s.set_visible(False) for s in ax.spines.values()]; ax.set_ylim(-16,14)
    ax.text(0,m[0]+.8,f"+{m[0]:.1f}%",ha="center",fontsize=F); ax.text(1,m[1]-2.9,f"\u2212{-m[1]:.1f}%",ha="center",fontsize=F); ax.text(0,-2.6,"256 B",ha="center",fontsize=F); ax.text(1,1.1,"1,024 B",ha="center",fontsize=F)
    a.text(84.5,8.5,"Mean age with SAIDA against\nthe coded batch, median of\n176 recorded links",ha="center",va="center",fontsize=F-1); return f
ALL=dict(system=fig_system,validation=fig_validation,redundancy=fig_redundancy,packet_size=fig_size,real_links=fig_real,percentiles=fig_perc)
if __name__=="__main__":
    os.makedirs(OUT,exist_ok=True)
    for k,fn in ALL.items(): f=fn(); f.savefig(OUT+k+".pdf"); plt.close(f)
    f=graphical(); f.savefig(OUT+"graphical_abstract.png",bbox_inches=None,dpi=300); f.savefig(OUT+"graphical_abstract.pdf",bbox_inches=None); plt.close(f)
