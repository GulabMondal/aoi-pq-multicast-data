
#include <stdint.h>
#include <string.h>
static uint64_t s[4];
static inline uint64_t rl(uint64_t x,int k){return (x<<k)|(x>>(64-k));}
static inline double U(){uint64_t r=rl(s[1]*5,7)*9,t=s[1]<<17;s[2]^=s[0];s[3]^=s[1];s[1]^=s[2];s[0]^=s[3];s[2]^=t;s[3]=rl(s[3],45);return (r>>11)*0x1.0p-53;}
static void seed(uint64_t z){for(int i=0;i<4;i++){z+=0x9e3779b97f4a7c15ULL;uint64_t x=z;x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;x=(x^(x>>27))*0x94d049bb133111ebULL;s[i]=x^(x>>31);}}
/* mode 0: all-or-nothing batch, k of n. mode 1: kd systematic data packets then parity; packet usable when received
   and >=m packets in (authentication decoded); lost packets rebuilt when kd packets in. gap=slots of other groups. */
void sim(int mode,int kd,int n,int m,long gap,double p,double B,long cyc,uint64_t sd,double*out){
 seed(sd); double r=1/B,q=p*r/(1-p),lam=1-q-r,lg=1; for(long i=0;i<gap;i++){lg*=lam; if(lg<1e-15&&lg>-1e-15){lg=0;break;}}
 double pb0=p*(1-lg), pb1=p+(1-p)*lg; /* P(bad after gap | good/bad) */
 int bad=U()<p; int M=mode?kd:1; static double last[4096],ag[4096]; static int seen[4096]; double area=0,tot=0; long del=0;
 for(int i=0;i<M;i++)seen[i]=0; static int rx[8192]; double C=n+gap;
 for(long c=0;c<cyc;c++){ int cnt=0,tm=-1,tk=-1;
  for(int t=0;t<n;t++){ rx[t]=!bad; if(!bad){cnt++; if(cnt==m)tm=t+1; if(cnt==kd)tk=t+1;} bad = bad ? (U()>=r) : (U()<q); }
  if(gap>0){ /* bad currently is state of slot n; advance gap slots */ bad = U() < (bad?pb1:pb0); }
  for(int i=0;i<M;i++){ double v=-1; if(!mode){ if(tk>0)v=tk; } else if(tm>0){ if(rx[i]) v=(i+1>tm)?i+1:tm; if(tk>0){double w=tk>tm?tk:tm; if(v<0||w<v)v=w;} }
   if(v>0){ del++; double T=c*C+v; if(seen[i]){double Y=T-last[i]; area+=ag[i]*Y+Y*Y/2; tot+=Y;} last[i]=T;ag[i]=v;seen[i]=1; } } }
 out[0]=tot>0?area/tot:1e18; out[1]=(double)del/((double)cyc*M); }
/* TESLA-type reference: every packet has own MAC, sampled at its own send time; usable at first packet received >=d slots later */
void tesla(int kd,int d,double p,double B,long slots,uint64_t sd,double*out){ seed(sd); double r=1/B,q=p*r/(1-p); int bad=U()<p;
 static double last[4096],ag[4096]; static int seen[4096]; for(int i=0;i<kd;i++)seen[i]=0; double area=0,tot=0; long head=0,del=0; static long buf[1<<16]; long bt=0,bh=0;
 for(long t=0;t<slots;t++){ if(!bad){ while(bh<bt && buf[bh&65535]+d<=t){ long a=buf[bh&65535]; int i=a%kd; double T=t+1; if(seen[i]){double Y=T-last[i];area+=ag[i]*Y+Y*Y/2;tot+=Y;} last[i]=T;ag[i]=T-a;seen[i]=1;bh++;del++; } buf[bt&65535]=t;bt++; } bad=bad?(U()>=r):(U()<q);} out[0]=area/tot;out[1]=(double)del/slots; }
