
#include <stdint.h>
/* Mean age when a recorded loss trace is replayed as a loop. x[t]=1 received. Every start phase is used once.
   kd data packets sent first, n sent, m needed to verify, C = n*g slots per cycle. out: age, delivery */
static long gcdl(long a,long b){while(b){long t=a%b;a=b;b=t;}return a;}
void replay(const uint8_t*x,long T,int kd,int n,int m,int g,double*out){
 long C=(long)n*g,G=gcdl(T,C),cyc=T/G; int K=kd>m?kd:m; int M=(m==kd)?1:kd; double area=0,tot=0; long del=0;
 static __thread double first[4096],fa[4096],last[4096],la[4096];
 for(long o=0;o<G;o++){ for(int i=0;i<M;i++)first[i]=-1; long s=o;
  for(long c=0;c<cyc;c++){ int cnt=0,tm=-1,tk=-1; long p=s;
   for(int t=0;t<n;t++){ if(x[p]){cnt++; if(cnt==m)tm=t+1; if(cnt==K){tk=t+1;break;}} if(++p==T)p=0; }
   if(tm>0) for(int i=0;i<M;i++){ double v=-1; if(M==1)v=tk; else { long q=s+i; q%=T; if(x[q]) v=(i+1>tm)?i+1:tm; if(tk>0&&(v<0||tk<v))v=tk; }
     if(v>0){ del++; double Z=(double)c*C+v; if(first[i]<0){first[i]=Z;fa[i]=v;} else {double Y=Z-last[i]; area+=la[i]*Y+Y*Y/2; tot+=Y;} last[i]=Z;la[i]=v; } }
   s=(s+C)%T; }
  for(int i=0;i<M;i++){ if(first[i]<0){out[0]=1e18;out[1]=0;return;} double Y=first[i]+(double)cyc*C-last[i]; area+=la[i]*Y+Y*Y/2; tot+=Y; } }
 out[0]=area/tot; out[1]=(double)del/((double)cyc*G*M); }

/* like replay, for a share z of the time: out = mean age, delivery, age not exceeded for a share z of the time (one slot resolution, interpolated) */
#include <stdlib.h>
#include <string.h>
void replay_level(const uint8_t*x,long T,int kd,int n,int m,int g,double z,double*out){
 long C=(long)n*g,G=gcdl(T,C),cyc=T/G,HN=1L<<22; int K=kd>m?kd:m; int M=(m==kd)?1:kd; double*H=calloc(HN+1,sizeof(double)); long*first=malloc(M*sizeof(long)),*fa=malloc(M*sizeof(long)),*last=malloc(M*sizeof(long)),*la=malloc(M*sizeof(long)); long del=0;
 #define ADD(a,Y) {long A_=(a),E_=A_+(Y);if(A_>HN)A_=HN;if(E_>HN)E_=HN;H[A_]++;H[E_]--;}
 for(long o=0;o<G;o++){ for(int i=0;i<M;i++)first[i]=-1; long s=o;
  for(long c=0;c<cyc;c++){ int cnt=0,tm=-1,tk=-1; long p=s;
   for(int t=0;t<n;t++){ if(x[p]){cnt++; if(cnt==m)tm=t+1; if(cnt==K){tk=t+1;break;}} if(++p==T)p=0; }
   if(tm>0) for(int i=0;i<M;i++){ long v=-1; if(M==1)v=tk; else { long q=(s+i)%T; if(x[q]) v=(i+1>tm)?i+1:tm; if(tk>0&&(v<0||tk<v))v=tk; }
     if(v>0){ del++; long Z=c*C+v; if(first[i]<0){first[i]=Z;fa[i]=v;} else ADD(la[i],Z-last[i]) last[i]=Z;la[i]=v; } }
   s=(s+C)%T; }
  for(int i=0;i<M;i++){ if(first[i]<0){out[0]=out[2]=1e18;out[1]=0;goto end;} ADD(la[i],first[i]+cyc*C-last[i]) } }
 { double cur=0,tot=0,mean=0; for(long a=0;a<HN;a++){cur+=H[a];tot+=cur;mean+=cur*(a+.5);} out[0]=mean/tot; double c=0; cur=0; out[2]=HN; for(long a=0;a<HN;a++){cur+=H[a]; if(c+cur>=z*tot){out[2]=a+(z*tot-c)/cur;break;} c+=cur;} }
 out[1]=(double)del/((double)cyc*G*M); end: free(H);free(first);free(fa);free(last);free(la); }
