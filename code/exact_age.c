
#include <math.h>
#include <stdlib.h>
#include <string.h>
/* exact mean age of information, two-state loss channel. kd data packets sent first, n sent in all, m needed to verify.
   data packet i is usable when (it arrived and >=m arrived) or when K=max(kd,m) arrived. gap = slots of the other groups. */
static void chanpow(double p,double lam,double e,double M[2][2]){double l=(lam==0&&e==0)?1:pow(lam,e);double a[2]={1-p,p};for(int i=0;i<2;i++)for(int j=0;j<2;j++)M[i][j]=a[j]+l*((i==j)-a[j]);}
static void mul(double A[2][2],double B[2][2],double C[2][2]){for(int i=0;i<2;i++)for(int j=0;j<2;j++)C[i][j]=A[i][0]*B[0][j]+A[i][1]*B[1][j];}
void age(int kd,int n,int m,double gap,double p,double B,double*out){
 double r=1/B,q=p*r/(1-p),lam=1-q-r,P[2][2]={{1-q,q},{r,1-r}},G[2][2],PC[2][2],pi[2]={1-p,p};
 double C=n+gap; chanpow(p,lam,gap,G); chanpow(p,lam,C,PC); int K=kd>m?kd:m; int same=(m==kd); int I=same?1:kd; double sa=0,sd=0;
 double (*T)[2][2]=malloc((n+1)*sizeof*T); for(int e=0;e<=n;e++)chanpow(p,lam,e,T[e]);
 int sz=(K+1)*2; double*W=malloc(sz*4*sizeof(double)),*N=malloc(sz*4*sizeof(double));
 #define X(A,c,o,a,b) A[(((c)*2+(o))*2+(a))*2+(b)]
 for(int i=1;i<=I;i++){ memset(W,0,sz*4*sizeof(double)); X(W,0,0,0,0)=1; X(W,0,0,1,1)=1; double S0[2][2]={{0}},S1[2][2]={{0}};
  for(int t=1;t<=n;t++){ memset(N,0,sz*4*sizeof(double)); double D[2][2]={{0}}; int cm=t<K+1?t:K+1;
   for(int c=0;c<cm;c++)for(int o=0;o<2;o++)for(int a=0;a<2;a++){ double g=X(W,c,o,a,0),b=X(W,c,o,a,1); if(g==0&&b==0)continue;
     int o2=o||(t==i),c2=c+1; if(c2>=K||(o2&&c2>=m)){D[a][0]+=g*P[0][0];D[a][1]+=g*P[0][1];} else {X(N,c2,o2,a,0)+=g*P[0][0];X(N,c2,o2,a,1)+=g*P[0][1];}
     X(N,c,o,a,0)+=b*P[1][0];X(N,c,o,a,1)+=b*P[1][1]; }
   double E[2][2]; mul(D,T[n-t],E); for(int a=0;a<2;a++)for(int b=0;b<2;b++){S0[a][b]+=E[a][b];S1[a][b]+=t*E[a][b];}
   double*z=W;W=N;N=z; }
  double A[2][2],H[2][2]; mul(S0,G,A);mul(S1,G,H); double a=1-(PC[0][0]-A[0][0]),b=-(PC[0][1]-A[0][1]),c=-(PC[1][0]-A[1][0]),d=1-(PC[1][1]-A[1][1]),det=a*d-b*c;
  double x0=(pi[0]*d-pi[1]*c)/det,x1=(-pi[0]*b+pi[1]*a)/det; sa+=C*(x0+x1-0.5)+x0*(H[0][0]+H[0][1])+x1*(H[1][0]+H[1][1]); sd+=pi[0]*(A[0][0]+A[0][1])+pi[1]*(A[1][0]+A[1][1]); }
 out[0]=sa/I; out[1]=sd/I; free(W);free(N);free(T); }
