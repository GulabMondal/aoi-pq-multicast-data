
#include <stdint.h>
double inter(const uint8_t*x,long T,int k,int n,int g,int dp){ /* dp groups share a run of dp*n slots; a group is sampled at its first packet */
 long C=(long)n*g; static double last[4096],la[4096]; static int seen[4096]; for(int i=0;i<g;i++)seen[i]=0; double area=0,tot=0;
 for(long c=0;(c+1)*C<=T;c++) for(int a=0;a<g;a++){ long s=c*C+(long)(a/dp)*dp*n+a%dp; int cnt=0; for(int t=0;t<n;t++) if(x[s+(long)t*dp]&&++cnt==k){ double v=(double)t*dp+1,Z=s+v; if(seen[a]){double Y=Z-last[a];area+=la[a]*Y+Y*Y/2;tot+=Y;} last[a]=Z;la[a]=v;seen[a]=1;break; } }
 return area/tot; }
