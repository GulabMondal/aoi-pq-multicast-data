#include <math.h>
#include <stdlib.h>
#include "exact_age.c"
#include "age_distribution.c"
/* Complete search for the best layout. Readings are never split across SAIDA or hybrid packets.
   scheme 0 coded batch, 1 SAIDA, 2 hybrid, 3 Merkle paths. N readings of r bytes, signature S, payload L. nr receivers with loss p[], burst B[].
   obj 0 mean age averaged over receivers, 1 mean age of the worst receiver, 2 age at level z (receiver 0). eta = smallest allowed delivery. gfix>0 fixes g.
   out: value, delivery (smallest over receivers), kd, n, m, g, layouts evaluated. */
typedef struct{double lb;int kd,n,m,g;}Y;
static int cmp(const void*a,const void*b){double x=((Y*)a)->lb,y=((Y*)b)->lb;return x<y?-1:x>y;}
/* lower bound on the age at level z when a group needs at least m0 slots and a cycle has C: (1-p) Pr(U>a) + p Pr(U0+tau>a) with U the loss-free age and tau the time already spent in a burst */
static double LP,LR,LZ=-1; static float*QT; enum{QC=6000,QM=400};
static double tailb(double C,double m0,double a){ double d=a-m0,s=0,x=1-LR; if(d<0)return 1; double f=floor(d); double ones=C-1-f; if(ones>0)s+=ones; double k=f<C-1?f:C-1; /* u=0..k: x^(d-u+1) */ s+=LR<1?pow(x,d-k+1)*(1-pow(x,k+1))/LR:0; double up=(m0+C-a)/C; return (1-LP)*(up>0?(up<1?up:1):0)+LP*s/C; }
static double qbound(int C,int m0){ if(!QT)QT=calloc((size_t)QC*QM,sizeof(float)); int in=C<QC&&m0<QM; if(in&&QT[(size_t)C*QM+m0]>0)return QT[(size_t)C*QM+m0]; double lo=m0,hi=m0+C+1; while(tailb(C,m0,hi)>1-LZ)hi*=1.5; for(int i=0;i<40;i++){double x=(lo+hi)/2; if(tailb(C,m0,x)>1-LZ)lo=x;else hi=x;} if(in)QT[(size_t)C*QM+m0]=(float)(lo*(1-2e-7)); return lo; }
static double lbound(int o,double z,int kd,int n,int m,int g,double ad){int K=kd>m?kd:m; double C=(double)n*g; if(o==2)return qbound(n*g,m<K?m:K); double v=m>=kd?m:(m*(double)m+(kd*(kd+1.)-m*(m+1.))/2)/kd; return C/2+v+ad;}
/* percentile bound for n = kd: the age is stochastically at least m0 + U + C G with Pr(G>=j) = p^j (Theorem 2, delivery at most 1-p) */
static double geo(double C,double m0){ double e=1-LZ,a=1; int h=0; while(a*LP>e){a*=LP;h++;} double f=1-(e-a*LP)/(a*(1-LP)); return (m0+C*(h+f))*(1-1e-9); }
/* second bound for layouts without data parity (n = kd): a reading needs its own packet, so by Theorem 2 A >= C(1/2 + p/(1-p)) + mean loss-free slot. It replaces p(B-1) by max(p(B-1), C p/(1-p)). */
static int NR;static const double*GP,*GB; static double extra(int o,double C){ if(o==2)return 0; double v=o==1?-1e300:0; for(int j=0;j<NR;j++){double a=GP[j]*(GB[j]-1),b=C*GP[j]/(1-GP[j]); if(b>a)a=b; if(o==0)v+=a/NR;else if(a>v)v=a;} return v; }
static Y*buf;static long nb,cb; static void put(double l,int kd,int n,int m,int g){if(nb==cb){cb=cb?2*cb:4096;buf=realloc(buf,cb*sizeof(Y));}buf[nb++]=(Y){l,kd,n,m,g};}
static void list(int sc,int N,int r,int S,int L,int o,double z,double ad,double cap,int gfix,int nmax){ nb=0;
 for(int g=gfix>0?gfix:1;g<=(gfix>0?gfix:N);g++){ int q=(N+g-1)/g; if(lbound(o,z,1,1,1,g,ad)>=cap)break;
  if(sc==0){int k=(q*r+S+L-1)/L;for(int n=k;n<=nmax;n++){double l=lbound(o,z,k,n,k,g,ad);if(l>=cap)break; if(n==k){if(o<2)l=lbound(o,z,k,n,k,g,extra(o,(double)n*g));else{double y=geo((double)n*g,k);if(y>l)l=y;}if(l>=cap)continue;} put(l,k,n,k,g);}continue;}
  for(int kd=1;kd<=nmax;kd++){ if(lbound(o,z,kd,kd,1,g,ad)>=cap)break; double ex=o<2?extra(o,(double)kd*g):ad; if(sc!=2&&(o<2?lbound(o,z,kd,kd,1,g,ex):geo((double)kd*g,1))>=cap)break; if((long)kd*((L-1)/r)<q)continue; int depth=0;while((1<<depth)<kd)depth++;
   for(int n=kd;n<=(sc==2?nmax:kd);n++){ if(lbound(o,z,kd,n,1,g,ad)>=cap)break;
    for(int m=1;m<=n;m++){double l=lbound(o,z,kd,n,m,g,n==kd?ex:ad);if(l>=cap)break; if(o==2&&n==kd){double y=geo((double)n*g,m);if(y>l)l=y;if(l>=cap)break;} int sh=sc==3?32*depth+(S+m-1)/m:(kd*32+S+m-1)/m; if(L>sh&&(long)kd*((L-sh)/r)>=q)put(l,kd,n,m,g);} } } }
 qsort(buf,nb,sizeof(Y),cmp); }
int search(int sc,int N,int r,int S,int L,int nr,const double*p,const double*B,int o,double z,double eta,int gfix,int nmax,double*out){
 NR=nr;GP=p;GB=B; double ad=o==1?-1e300:0;for(int j=0;j<nr;j++){double a=p[j]*(B[j]-1);if(o==0)ad+=a/nr;if(o==1&&a>ad)ad=a;}
 if(o==2){LP=p[0];LR=1/B[0];LZ=z;if(QT)memset(QT,0,(size_t)QC*QM*sizeof(float));}
 double cap=(o==2?0:ad)+8,bst=1e300; Y by={0};double bd=0; long ev=0;
 for(int pass=0;pass<60;pass++){ list(sc,N,r,S,L,o,z,ad,cap,gfix,nmax); long lim=(bst<1e299)?nb:(nb<60?nb:60);
  for(long i=0;i<nb;i++){ Y*y=buf+i; if(y->lb>=bst||(bst<1e299&&cap<bst&&i>=lim))break; double v=0,dl=1; ev++;
   for(int j=0;j<nr;j++){double q[2];age(y->kd,y->n,y->m,(double)y->n*(y->g-1),p[j],B[j],q); if(q[1]<dl)dl=q[1]; if(o==0)v+=q[0]/nr;else if(o==1&&q[0]>v)v=q[0];}
   if(dl<eta)continue;
   if(o==2){double rr=1/B[0],qq=p[0]*rr/(1-p[0]),P[4]={1-qq,qq,rr,1-rr},e[2]={0,1},t[2]={-1,0},zz[1]={z};(void)t;AMAX=bst;age_quantiles(2,P,e,y->kd,y->n,y->m,y->g,1,zz,&v);AMAX=1e300;}
   if(v<bst){bst=v;by=*y;bd=dl;} }
  if(bst<=cap)break; cap=bst<1e299?bst*(1+1e-12):cap*1.8; if(cap>1e6)return 0; }
 out[0]=bst;out[1]=bd;out[2]=by.kd;out[3]=by.n;out[4]=by.m;out[5]=by.g;out[6]=ev;return 1; }
