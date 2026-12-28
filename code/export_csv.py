"""Writes the result files in data/*.json, and the points drawn in Figs. 3, 4 and 6, as CSV tables to ../data."""
import csv, json, os
import numpy as np
H=os.path.dirname(os.path.abspath(__file__)); os.chdir(H); J=lambda f:json.load(open("data/"+f+".json"))
def save(name,head,rows):
    with open(os.path.join("..","data",name),"w",newline="") as f: w=csv.writer(f); w.writerow(head); w.writerows(rows)
    print(name,len(rows))
LAY=["data_packets","packets_sent","packets_to_verify","groups"]
T=J("tables"); r=[]
NM={"one":"ML-DSA-44, sign each reading","batch g=1":"ML-DSA-44, one coded batch","batch":"ML-DSA-44, coded batch","saida":"ML-DSA-44, SAIDA","merkle":"ML-DSA-44, Merkle paths","batch 90%":"ML-DSA-44, coded batch, delivery at least 90%","hybrid 90%":"ML-DSA-44, hybrid, delivery at least 90%","batch 99%":"ML-DSA-44, coded batch, delivery at least 99%","none":"no authentication","p99 batch":"ML-DSA-44, coded batch","p99 saida":"ML-DSA-44, SAIDA","p99 hybrid":"ML-DSA-44, hybrid","p99 FN batch":"FN-DSA-512, coded batch","p99 FN saida":"FN-DSA-512, SAIDA","p99 FN hybrid":"FN-DSA-512, hybrid"}
for k,(q,m,z,dl) in T["baselines"].items():
    B,n=k.split(" ",1); name=NM.get(n) or n.replace(" batch",", coded batch").replace(" saida",", SAIDA"); r.append([name,"lowest A99" if n.startswith("p99") else "lowest mean age",.2,float(B)]+q+[m]+z+[dl])
save("table4_table6_main_example.csv",["scheme","design_goal","loss","mean_burst"]+LAY+["mean_age","median_age","a95","a99","delivery"],r)
r=[]
for a,x,_ in T["schemes"]:
    for s,y in zip(("coded batch","SAIDA","hybrid"),x): r.append(a+[s]+y[2:6]+y[:2])
save("table5_scheme_comparison.csv",["system","signature","packet_bytes","loss","mean_burst","scheme"]+LAY+["mean_age","delivery"],r)
r=[]
for s in J("sweep"):
    for n,y in (("coded batch",s[5]),("SAIDA",s[6])): r.append([s[0],s[1],s[4],s[2],s[3],n]+y[2:6]+y[:2])
save("figure5_packet_size_sweep.csv",["system","signature","packet_bytes","loss","mean_burst","scheme"]+LAY+["mean_age","delivery"],r)
save("wrong_channel_estimates.csv",["signature_bytes","packet_bytes","true_loss","true_mean_burst","loss_factor","burst_factor","excess_age_percent"],T["wrong"])
r=[]
for s,b,x in J("interleaving") if len(J("interleaving")[0])==3 else []:
    for d,y in zip((1,2,4),x): r.append([s,b,d]+y)
save("table7_interleaving.csv",["system_and_signature","mean_burst","interleaving_depth","mean_age","data_packets","packets_sent","groups"],r)
r=[]
for n,x in J("timing").items():
    for o,(m,p) in x.items(): r.append([n,{"recv":"receive"}.get(o,o),m,p])
save("table8_processing_times.csv",["item","operation","median_microseconds","percentile95_microseconds"],r)
R=J("real_links"); SIX=[(13,13,13,1),(13,20,13,1),(9,15,9,2),(11,11,6,2),(7,7,6,3),(5,5,5,5)]; a=[];b=[];c=[];d=[]
for x in R:
    k=[x["sender"],x["receiver"]]; row=k+[x["silent"]]
    for sp,n in (("odd/even","odd/even"),("in time","time")):
        o=x[sp]; row+=[o["p"],o["B"]]
        for q,v in zip(SIX,o["six"]): b.append(k+[n]+list(q)+v)
        for s,v in o["set"].items():
            sg,L=s.rsplit(" ",1)
            for sc,y in zip(("coded batch","SAIDA"),v): c.append(k+[n,sg,L,sc]+y)
        for sc,g,q,m,z in o["p99"]: d.append(k+[n,{"batch":"coded batch","saida":"SAIDA"}[sc],"lowest mean age" if g=="mean" else "lowest A99"]+q+[m,z])
    a.append(row)
save("flocklab_links.csv",["sender","receiver","share_of_fully_lost_tests","loss_fitted_odd_tests","mean_burst_fitted_odd_tests","loss_fitted_first_half","mean_burst_fitted_first_half"],a)
save("flocklab_fixed_layouts.csv",["sender","receiver","split"]+LAY+["measured_mean_age","two_state_mean_age","independent_loss_mean_age","four_state_mean_age","measured_a99","two_state_a99","four_state_a99"],b)
save("flocklab_designed_layouts.csv",["sender","receiver","split","signature","packet_bytes","scheme","measured_mean_age","predicted_mean_age"],c)
save("flocklab_percentile_designs.csv",["sender","receiver","split","scheme","design_goal"]+LAY+["measured_mean_age","measured_a99"],d)
r=[]; G=J("real_groups"); M=J("group_info"); assert len(G)==len(M)
for i,(g,m) in enumerate(zip(G,M)):
    for k,v in g.items():
        sg,L,go=k.rsplit(" ",2)
        for j,s in enumerate(("coded batch","SAIDA")): r.append([m["sender"],m["receivers"],m["tests"],m["correlation"],sg,L,"average over receivers" if go=="mean" else "worst receiver",s,v["measured"][j],v["predicted"][j],v["own"]])
save("multicast_groups.csv",["sender","receivers","common_tests","loss_correlation_between_receivers","signature","packet_bytes","design_goal","scheme","measured_age","predicted_age","measured_age_with_own_layout_per_receiver"],r); print("median loss correlation %.2f"%np.median([m["correlation"] for m in M]))
import make_figures as F
NAME={"figure3_validation.csv":{F.OR:"Coded batch, 9 of 15",F.GN:"Coded batch, 5 of 5",F.BL:"SAIDA, 6 of 11"},"figure6_percentiles.csv":{F.OR:"Coded batch, all layouts not beaten",F.BL:"SAIDA, all layouts not beaten"}}
for name,fn in (("figure3_validation.csv",F.fig_validation),("figure4_redundancy.csv",F.fig_redundancy),("figure6_percentiles.csv",F.fig_perc)):
    f=fn(); r=[]
    for ax in f.axes:
        t=(ax.get_title(loc="left") or "")[:3]; last=""
        if not t: continue
        for l in ax.lines:
            if name.startswith("figure3") and t=="(a)" and l.get_linestyle()=="None": continue
            n=l.get_label(); x,y=np.asarray(l.get_xdata(),float),np.asarray(l.get_ydata(),float)
            if l.get_transform()!=ax.transData: continue
            for u,v in zip(x,y): r.append([t,"curve",n.replace("$","") if not n.startswith("_") else NAME[name][l.get_color()],u,v,""])
        for q in ax.containers:
            if hasattr(q,"lines"):
                for u,v in zip(*[np.asarray(z,float) for z in q.lines[0].get_data()]): r.append([t,"simulated mean",NAME[name][q.lines[0].get_color()],u,v,""])
        xt=[z.get_text() for z in ax.get_xticklabels()]; yt=[z.get_text() for z in ax.get_yticklabels()]
        for im in ax.images:
            z=np.asarray(im.get_array())
            for i in range(z.shape[0]):
                for j in range(z.shape[1]): r.append([t,"cell","",xt[j] if j<len(xt) else j,yt[i] if i<len(yt) else i,z[i,j]])
    save(name,["panel","kind","series","x","y","value"],r)
