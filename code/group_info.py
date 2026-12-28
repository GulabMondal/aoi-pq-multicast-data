"""Lists the multicast groups used by real_links.py: sender, number of receivers, common tests, and the median pairwise correlation of losses on the even-numbered tests.
Usage: python group_info.py FOLDER_WITH_THE_THREE_MONTHLY_ZIP_FILES      Writes data/group_info.json."""
import json, sys
import numpy as np
from common import flat, flocklab
st=flocklab(sys.argv[1]); out=[]
for snd in sorted({k[0] for k in st},key=int):
    R={r:v for (s,r),v in st.items() if s==snd and len(v)>=500 and 1-np.mean([a.count("1") for a in v.values()])/100<=.4}
    if len(R)<3: continue
    com=sorted(set.intersection(*[set(v) for v in R.values()]))
    if len(com)<300: continue
    Z=np.array([1.-flat(np.frombuffer("".join(v[t] for t in com).encode(),np.uint8).reshape(-1,100)[1::2]-48) for v in R.values()]); Z=Z[Z.std(1)>0]; c=np.corrcoef(Z)
    out.append(dict(sender=snd,receivers=len(R),tests=len(com),correlation=float(np.median(c[np.triu_indices(len(c),1)]))))
json.dump(out,open("data/group_info.json","w")); print(len(out),"groups,",sum(o["receivers"] for o in out),"links, median correlation %.3f"%np.median([o["correlation"] for o in out]))
