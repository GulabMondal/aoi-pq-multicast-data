
#include <math.h>
#include <stdlib.h>
#include <string.h>
/* Theorem 1 for any finite-state channel: s states, transition matrix P (row-major), loss probability e[] in each state.
   Same layouts as exact_age.c. out: mean age, delivery. Gap and cycle powers by repeated squaring. */
#define MX 6
typedef struct{double a[MX][MX];}M;
static void mul(int s,const M*A,const M*B,M*C){M R;for(int i=0;i<s;i++)for(int j=0;j<s;j++){double v=0;for(int k=0;k<s;k++)v+=A->a[i][k]*B->a[k][j];R.a[i][j]=v;}*C=R;}
static void ident(int s,M*A){memset(A,0,sizeof*A);for(int i=0;i<s;i++)A->a[i][i]=1;}
static void powm(int s,M A,long e,M*R){ident(s,R);while(e){if(e&1)mul(s,R,&A,R);mul(s,&A,&A,&A);for(int i=0;i<s;i++){double z=0;for(int j=0;j<s;j++)z+=A.a[i][j];for(int j=0;j<s;j++)A.a[i][j]/=z;}e>>=1;}}
void age_hmm(int s,const double*Pp,const double*e,int kd,int n,int m,int g,double*out){
 M P,Gm,PC,Pr,Pl; memset(&P,0,sizeof P);Pr=P;Pl=P; for(int i=0;i<s;i++)for(int j=0;j<s;j++){P.a[i][j]=Pp[i*s+j];Pr.a[i][j]=(1-e[i])*Pp[i*s+j];Pl.a[i][j]=e[i]*Pp[i*s+j];}
 long C=(long)n*g; powm(s,P,C-n,&Gm);powm(s,P,C,&PC); M inf;powm(s,P,1L<<40,&inf); double pi[MX];{double z=0;for(int j=0;j<s;j++)z+=inf.a[0][j];for(int j=0;j<s;j++)pi[j]=inf.a[0][j]/z;}
 M*T=malloc((n+1)*sizeof(M)); ident(s,&T[0]);for(int t=1;t<=n;t++)mul(s,&T[t-1],&P,&T[t]);
 int K=kd>m?kd:m,I=(m==kd)?1:kd; double sa=0,sd=0; M*W=malloc(2*(K+1)*sizeof(M)),*N=malloc(2*(K+1)*sizeof(M));
 for(int i=1;i<=I;i++){ memset(W,0,2*(K+1)*sizeof(M)); ident(s,&W[0]); M S0,S1;memset(&S0,0,sizeof S0);S1=S0;
  for(int t=1;t<=n;t++){ memset(N,0,2*(K+1)*sizeof(M)); M D;memset(&D,0,sizeof D); int cm=t<K?t:K;
   for(int c=0;c<cm;c++)for(int o=0;o<2;o++){ if(o&&t<=i)continue; M r,l;mul(s,&W[2*c+o],&Pr,&r);mul(s,&W[2*c+o],&Pl,&l); int o2=o||t==i,c2=c+1; M*d=(c2>=K||(o2&&c2>=m))?&D:&N[2*c2+o2];
     for(int a=0;a<s;a++)for(int b=0;b<s;b++){d->a[a][b]+=r.a[a][b];N[2*c+o].a[a][b]+=l.a[a][b];} }
   M E;mul(s,&D,&T[n-t],&E);for(int a=0;a<s;a++)for(int b=0;b<s;b++){S0.a[a][b]+=E.a[a][b];S1.a[a][b]+=t*E.a[a][b];} M*z=W;W=N;N=z; }
  mul(s,&S0,&Gm,&S0);mul(s,&S1,&Gm,&S1); /* solve x(I-F)=pi, F=PC-S0 */
  double Q[MX][MX+1];for(int j=0;j<s;j++){for(int k=0;k<s;k++)Q[j][k]=(j==k)-(PC.a[k][j]-S0.a[k][j]);Q[j][s]=pi[j];}
  for(int c=0;c<s;c++){int p=c;for(int r=c+1;r<s;r++)if(fabs(Q[r][c])>fabs(Q[p][c]))p=r;for(int k=0;k<=s;k++){double z=Q[c][k];Q[c][k]=Q[p][k];Q[p][k]=z;}for(int r=0;r<s;r++)if(r!=c){double f=Q[r][c]/Q[c][c];for(int k=c;k<=s;k++)Q[r][k]-=f*Q[c][k];}}
  double x1=0,b=0,dl=0;for(int j=0;j<s;j++){double x=Q[j][s]/Q[j][j];x1+=x;for(int k=0;k<s;k++){b+=x*S1.a[j][k];dl+=pi[j]*S0.a[j][k];}} sa+=C*(x1-.5)+b;sd+=dl; }
 out[0]=sa/I;out[1]=sd/I;free(W);free(N);free(T); }
/* Baum-Welch for a hidden Markov loss channel on one long sequence y (1=received); P,e updated in place; returns log-likelihood */
double fit_hmm(int s,const unsigned char*y,long T,double*P,double*e,int iters){
 double*al=malloc(T*s*sizeof(double)),*sc=malloc(T*sizeof(double)); double ll=0,pi[MX];for(int i=0;i<s;i++)pi[i]=1.0/s;
 for(int it=0;it<iters;it++){ ll=0; for(long t=0;t<T;t++){double z=0;for(int j=0;j<s;j++){double v=0;if(t==0)v=pi[j];else for(int i=0;i<s;i++)v+=al[(t-1)*s+i]*P[i*s+j];v*=y[t]?1-e[j]:e[j];al[t*s+j]=v;z+=v;}sc[t]=z;ll+=log(z);for(int j=0;j<s;j++)al[t*s+j]/=z;}
  double be[MX],nb[MX],A[MX][MX]={{0}},g0[MX]={0},g1[MX]={0};for(int j=0;j<s;j++)be[j]=1;
  for(long t=T-1;t>=0;t--){for(int j=0;j<s;j++){double g=al[t*s+j]*be[j];g0[j]+=g;if(!y[t])g1[j]+=g;} if(t==0){for(int j=0;j<s;j++)pi[j]=al[j]*be[j];break;}
   for(int i=0;i<s;i++){nb[i]=0;for(int j=0;j<s;j++){double w=P[i*s+j]*(y[t]?1-e[j]:e[j])*be[j]/sc[t];nb[i]+=w;A[i][j]+=al[(t-1)*s+i]*w;}} memcpy(be,nb,sizeof be);}
  for(int i=0;i<s;i++){double r=0;for(int j=0;j<s;j++)r+=A[i][j]+1e-9;for(int j=0;j<s;j++)P[i*s+j]=(A[i][j]+1e-9)/r;e[i]=g1[i]/g0[i];if(e[i]<1e-7)e[i]=1e-7;if(e[i]>1-1e-7)e[i]=1-1e-7;} }
 free(al);free(sc);return ll; }
