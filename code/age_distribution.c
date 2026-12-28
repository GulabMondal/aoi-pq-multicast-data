#include <math.h>
#include <stdlib.h>
#include <string.h>
/* Exact distribution of the age of a verified reading for any finite-state loss channel (s states, P row-major, e = loss probability per state).
   kd data packets first, n sent, m needed to verify, g groups. quant: q levels z[0..nz-1] -> age in slots; returns the mean.
   Pr(age > hC+y) = (1/C) [ sum_{t<y} psi_{h+1}(t) + sum_{t>=y} psi_h(t) ],  psi_0 = 1, psi_j(t) = pi F^{j-1} (1 - Pr(V<=t)). */
static double AMAX=1e300; /* a level above this age is reported as 1e300 */
#define MX 6
typedef struct{double a[MX][MX];}M;
static void mm(int s,const M*A,const M*B,M*C){M R;for(int i=0;i<s;i++)for(int j=0;j<s;j++){double v=0;for(int k=0;k<s;k++)v+=A->a[i][k]*B->a[k][j];R.a[i][j]=v;}*C=R;}
static void idm(int s,M*A){memset(A,0,sizeof*A);for(int i=0;i<s;i++)A->a[i][i]=1;}
static void pw(int s,M A,long e,M*R){idm(s,R);while(e){if(e&1)mm(s,R,&A,R);mm(s,&A,&A,&A);for(int i=0;i<s;i++){double z=0;for(int j=0;j<s;j++)z+=A.a[i][j];for(int j=0;j<s;j++)A.a[i][j]/=z;}e>>=1;}}
double age_quantiles(int s,const double*Pp,const double*e,int kd,int n,int m,int g,int nz,const double*z,double*q){
 M P,Pr,Pl,PC,inf; memset(&P,0,sizeof P);Pr=P;Pl=P; for(int i=0;i<s;i++)for(int j=0;j<s;j++){P.a[i][j]=Pp[i*s+j];Pr.a[i][j]=(1-e[i])*Pp[i*s+j];Pl.a[i][j]=e[i]*Pp[i*s+j];}
 long C=(long)n*g; pw(s,P,C,&PC); pw(s,P,1L<<40,&inf); double pi[MX],zz=0;for(int j=0;j<s;j++)zz+=inf.a[0][j];for(int j=0;j<s;j++)pi[j]=inf.a[0][j]/zz;
 M*T=malloc((n+1)*sizeof(M)),Gp; idm(s,&T[0]);for(int t=1;t<=n;t++)mm(s,&T[t-1],&P,&T[t]); pw(s,P,C-n,&Gp);
 int K=kd>m?kd:m,I=(m==kd)?1:kd; size_t w=2*(K+1)*sizeof(M); M*W=malloc(w),*N=malloc(w),*F=malloc(I*sizeof(M)); double*U=malloc(I*(n+1)*s*sizeof(double)),*x=malloc(I*s*sizeof(double)),*p0=malloc((n+1)*sizeof(double)),*p1=malloc((n+1)*sizeof(double));
 for(int i=1;i<=I;i++){ memset(W,0,w);idm(s,&W[0]);M S0;memset(&S0,0,sizeof S0); double b[MX]={0}; double*u=U+(i-1)*(n+1)*s; for(int a=0;a<s;a++)u[a]=1;
  for(int t=1;t<=n;t++){ memset(N,0,w);M D;memset(&D,0,sizeof D);int cm=t<K?t:K;
   for(int c=0;c<cm;c++)for(int o=0;o<2;o++){ if(o&&t<=i)continue; M r,l;mm(s,&W[2*c+o],&Pr,&r);mm(s,&W[2*c+o],&Pl,&l);int o2=o||t==i,c2=c+1;M*d=(c2>=K||(o2&&c2>=m))?&D:&N[2*c2+o2];
    for(int a=0;a<s;a++)for(int k=0;k<s;k++){d->a[a][k]+=r.a[a][k];N[2*c+o].a[a][k]+=l.a[a][k];} }
   M E;mm(s,&D,&T[n-t],&E);for(int a=0;a<s;a++)for(int k=0;k<s;k++){S0.a[a][k]+=E.a[a][k];b[a]+=D.a[a][k];} for(int a=0;a<s;a++)u[t*s+a]=1-b[a]; M*y=W;W=N;N=y; }
  mm(s,&S0,&Gp,&S0); for(int a=0;a<s;a++)for(int k=0;k<s;k++)F[i-1].a[a][k]=PC.a[a][k]-S0.a[a][k]; for(int a=0;a<s;a++)x[(i-1)*s+a]=pi[a]; }
 for(int t=0;t<=n;t++)p0[t]=1; double mean=0; int iz=0;
 for(int k=0;k<nz;k++)q[k]=1e300;
 for(long h=0;h<2000000;h++){ if(h*(double)C>AMAX)break; for(int t=0;t<=n;t++){double v=0;for(int i=0;i<I;i++)for(int a=0;a<s;a++)v+=x[i*s+a]*U[i*(n+1)*s+t*s+a];p1[t]=v/I;}
  double s0=0;for(int t=0;t<n;t++)s0+=p0[t];s0+=(C-n)*p0[n]; double cur=s0/C;
  for(long y=0;y<C;y++){ double nx=cur+((y<n?p1[y]:p1[n])-(y<n?p0[y]:p0[n]))/C; mean+=(cur+nx)/2; while(iz<nz&&nx<=1-z[iz]){ q[iz]=h*(double)C+y+(cur>nx?(cur-(1-z[iz]))/(cur-nx):0); iz++; } cur=nx; }
  if(iz>=nz&&cur<1e-12)break; if(iz>=nz&&nz>0&&z[0]<0)break;
  for(int i=0;i<I;i++){double y[MX];for(int k=0;k<s;k++){y[k]=0;for(int a=0;a<s;a++)y[k]+=x[i*s+a]*F[i].a[a][k];}for(int k=0;k<s;k++)x[i*s+k]=y[k];} double*y=p0;p0=p1;p1=y; }
 free(T);free(W);free(N);free(F);free(U);free(x);free(p0);free(p1);return mean; }
