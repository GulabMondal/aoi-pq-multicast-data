"""Prototype sender and receiver for signed multicast with real signatures (ML-DSA, Ed25519) and a real k-of-n erasure code (zfec).
Payload bytes per packet are exactly L; the group number and packet index travel in the header and are not counted."""
import hashlib, math, struct, zfec
from cryptography.hazmat.primitives.asymmetric import ed25519
def keypair(name):
    if name=="Ed25519": k=ed25519.Ed25519PrivateKey.generate()
    else:
        from cryptography.hazmat.primitives.asymmetric import mldsa
        k=getattr(mldsa,name.replace("-","")+"PrivateKey").generate()
    return k,k.public_key()
def ctx(gid): return b"AoI-multicast"+struct.pack(">Q",gid)          # binds the group number (freshness, replay)
def split(b,k,size): b=b.ljust(k*size,b"\0"); return [b[i*size:(i+1)*size] for i in range(k)]
class Batch:
    """coded batch: data and signature coded together, any k of n packets restore both"""
    def __init__(s,sk,vk,dlen,slen,k,n,L): s.sk,s.vk,s.dlen,s.slen,s.k,s.n,s.L=sk,vk,dlen,slen,k,n,L; s.enc,s.dec=zfec.Encoder(k,n),zfec.Decoder(k,n)
    def send(s,gid,data): return s.enc.encode(split(data+s.sk.sign(ctx(gid)+data),s.k,s.L))
    def recv(s,gid,pk):
        """pk: list of (index, payload) in arrival order; yields (position in list, set of data packets released)"""
        if len(pk)<s.k: return []
        idx,bl=zip(*pk[:s.k]); b=b"".join(s.dec.decode(list(bl),list(idx))); d,sg=b[:s.dlen],b[s.dlen:s.dlen+s.slen]
        s.vk.verify(sg,ctx(gid)+d); return [(s.k-1,d)]
class Saida:
    """SAIDA: the packet hashes and the signature are coded m-of-n and spread; a packet is released alone"""
    def __init__(s,sk,vk,dlen,slen,n,m,L):
        s.sk,s.vk,s.dlen,s.slen,s.n,s.m,s.L=sk,vk,dlen,slen,n,m,L; s.share=math.ceil((32*n+slen)/m); s.cap=L-s.share; assert s.cap*n>=dlen
        s.enc,s.dec=zfec.Encoder(m,n),zfec.Decoder(m,n)
    def send(s,gid,data):
        c=split(data,s.n,s.cap); h=b"".join(hashlib.sha256(x).digest() for x in c); sh=s.enc.encode(split(h+s.sk.sign(ctx(gid)+h),s.m,s.share)); return [x+y for x,y in zip(c,sh)]
    def recv(s,gid,pk):
        if len(pk)<s.m: return []
        b=b"".join(s.dec.decode([p[s.cap:] for _,p in pk[:s.m]],[i for i,_ in pk[:s.m]])); h=b[:32*s.n]; s.vk.verify(b[32*s.n:32*s.n+s.slen],ctx(gid)+h)
        out=[]
        for j,(i,p) in enumerate(pk):
            if hashlib.sha256(p[:s.cap]).digest()==h[32*i:32*i+32]: out.append((max(j,s.m-1),(i,p[:s.cap])))
        return out
