import numpy as np, math
one=np.ones(2); I2=np.eye(2)
def chan(p,B): r=1/B; q=p*r/(1-p); return np.array([[1-q,q],[r,1-r]]),np.array([1-p,p])
def pw(P,pi,n):  # P^n in closed form
    lam=P[0,0]+P[1,1]-1; return np.outer(one,pi)+lam**n*(I2-np.outer(one,pi))
def age_from(S0,S1,PC,pi,C):
    """Theorem 1. S0=sum_v S_v, S1=sum_v v S_v (start state -> next-cycle start state)"""
    F=PC-S0; X=np.linalg.inv(I2-F); return C*(pi@X@one-0.5)+pi@X@S1@one, pi@S0@one
def batch(k,n,G,p,B):
    P,pi=chan(p,B); W=np.zeros((k,2,2)); W[0]=I2; S0=np.zeros((2,2)); S1=np.zeros((2,2))
    for t in range(1,n+1):
        fin=np.outer(W[k-1][:,0],P[0]); E=fin@pw(P,pi,n-t); S0+=E; S1+=t*E
        N=np.zeros_like(W); N[1:]=W[:-1,:,[0]]*P[0]; N+=W[:,:,[1]]*P[1]; W=N
    g=pw(P,pi,n*(G-1)); C=n*G; return age_from(S0@g,S1@g,pw(P,pi,C),pi,C)
def saida(n,m,G,p,B):   # n packets, m needed for the signature; average over packets
    P,pi=chan(p,B); C=n*G; g=pw(P,pi,n*(G-1)); PC=pw(P,pi,C)
    W=np.zeros((n,m+1,2,2)); W[:,0]=I2; S0=np.zeros((n,2,2)); S1=np.zeros((n,2,2)); idx=np.arange(1,n+1)
    for t in range(1,n+1):
        rec=W[:,:,:,[0]]*P[0]; los=W[:,:,:,[1]]*P[1]
        N=np.zeros_like(W); N[:,1:]=rec[:,:-1]; N[:,m]+=rec[:,m]
        lo=los.copy(); lo[idx==t]=0; 
        done=np.zeros((n,2,2)); after=idx<=t
        done[after]=N[after,m]; N[after,m]=0     # own packet in hand and m reached now
        N=N+lo; E=done@pw(P,pi,n-t); S0+=E; S1+=t*E; W=N
    r=[age_from(S0[i]@g,S1[i]@g,PC,pi,C) for i in range(n)]; return np.mean([a for a,_ in r]),np.mean([b for _,b in r])
