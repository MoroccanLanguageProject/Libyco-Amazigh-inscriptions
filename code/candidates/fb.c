// Exact forward pass and posterior sampling for "words + names" readings of one consonant string.
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#define ML 28
typedef struct{int V;double mu;double*mp;double*iD;int*hs,*hw,*hn;int nh;uint64_t*hk;int*po,*pa;float*pc;double*al[ML];int*st[ML];int*L[ML];int c[ML];int stamp;double nm[ML][ML],tot[ML],tn[ML];uint64_t r;}M;
static uint64_t key(const uint8_t*s,int n){uint64_t k=1;for(int i=0;i<n;i++)k=k*37+s[i]+1;return k*0x9E3779B97F4A7C15ULL;}
static double rnd(M*m){m->r^=m->r<<13;m->r^=m->r>>7;m->r^=m->r<<17;return (m->r>>11)*(1.0/9007199254740992.0);}
M*mk(int V,double mu,double*mp,double*iD,const uint8_t*sk,const int*so,int*po,int*pa,float*pc){M*m=calloc(1,sizeof(M));m->V=V;m->mu=mu;m->r=88172645463325252ULL;
 m->mp=malloc(8*V);memcpy(m->mp,mp,8*V);m->iD=malloc(8*(V+1));memcpy(m->iD,iD,8*(V+1));m->po=malloc(4*(V+1));memcpy(m->po,po,4*(V+1));m->pa=malloc(4*(po[V]+1));memcpy(m->pa,pa,4*po[V]);m->pc=malloc(4*(po[V]+1));memcpy(m->pc,pc,4*po[V]);
 int nh=1;while(nh<4*V)nh*=2;m->nh=nh;m->hk=calloc(nh,8);m->hn=calloc(nh,4);m->hs=calloc(nh,4);m->hw=malloc(4*V);int*sl=malloc(4*V);
 for(int w=0;w<V;w++){int n=so[w+1]-so[w];sl[w]=-1;if(!n||n>=ML)continue;uint64_t k=key(sk+so[w],n);int h=k>>32&(nh-1);while(m->hn[h]&&m->hk[h]!=k)h=(h+1)&(nh-1);m->hk[h]=k;m->hn[h]++;sl[w]=h;}
 int o=0;for(int h=0;h<nh;h++){m->hs[h]=o;o+=m->hn[h];}int*f=calloc(nh,4);for(int w=0;w<V;w++)if(sl[w]>=0)m->hw[m->hs[sl[w]]+f[sl[w]]++]=w;free(f);free(sl);
 for(int i=0;i<ML;i++){m->al[i]=malloc(8*(V+1));m->st[i]=calloc(V+1,4);m->L[i]=malloc(4*(V+1));}return m;}
static double cnt(M*m,int a,int b){int lo=m->po[b],hi=m->po[b+1],e=hi;while(lo<hi){int d=(lo+hi)/2;if(m->pa[d]<a)lo=d+1;else hi=d;}return lo<e&&m->pa[lo]==a?m->pc[lo]:0;}
// pn[i*ML+j]: name probability of s[i..j). brk: position no unit may cross (0 = none). Returns the total probability.
double fwd(M*m,const uint8_t*s,int n,int brk,const double*pn,double q,double rho,int words,int names){int V=m->V,S=++m->stamp;
 for(int j=0;j<=n;j++){m->c[j]=0;m->tot[j]=m->tn[j]=0;for(int i=0;i<=n;i++)m->nm[j][i]=0;}
 m->al[0][V]=1;m->st[0][V]=S;m->L[0][m->c[0]++]=V;m->tot[0]=1;
 for(int i=0;i<n;i++){if(m->tot[i]<=0)continue;double A=0;for(int t=0;t<m->c[i];t++){int a=m->L[i][t];A+=m->al[i][a]*m->iD[a];}
  double go=i?1-q:1;
  for(int j=i+1;j<=n;j++){if(brk>i&&brk<j)break;
   if(words){uint64_t k=key(s+i,j-i);int h=k>>32&(m->nh-1);while(m->hn[h]&&m->hk[h]!=k)h=(h+1)&(m->nh-1);
    for(int t=0;t<m->hn[h];t++){int b=m->hw[m->hs[h]+t];double x=m->mp[b]*A+m->tn[i]*m->mp[b]/m->mu;int p0=m->po[b],p1=m->po[b+1];
     if(p1-p0<4*m->c[i]){for(int p=p0;p<p1;p++){int a=m->pa[p];if(m->st[i][a]==S)x+=m->al[i][a]*m->iD[a]*m->pc[p];}}
     else for(int u=0;u<m->c[i];u++){int a=m->L[i][u];x+=m->al[i][a]*m->iD[a]*cnt(m,a,b);}
     x*=go*(1-rho);if(m->st[j][b]!=S){m->st[j][b]=S;m->al[j][b]=0;m->L[j][m->c[j]++]=b;}m->al[j][b]+=x;m->tot[j]+=x;}}
   if(names&&j-i>=2){double x=go*rho*m->tot[i]*pn[i*ML+j];m->nm[j][i]+=x;m->tn[j]+=x;m->tot[j]+=x;}}}
 return m->tot[n]*q;}
// after fwd: draw N readings. out: per reading up to 2*ML ints (token, end), token -1 = name; len in ol.
void sample(M*m,const uint8_t*s,int n,const int*wl,int N,int*out,int*ol,uint64_t seed){int V=m->V;m->r=seed*2654435761ULL+88172645463325252ULL;for(int z=0;z<10;z++)rnd(m);
 for(int z=0;z<N;z++){int*o=out+z*2*ML;int k=0,j=n;int nx=-2;
  while(j>0){ // choose state at j given next token nx (-2 end, -1 name, >=0 word)
   double T=0;double wn=m->tn[j]*(nx>=0?m->mp[nx]/m->mu:1);T=wn;
   #define W(a) (m->al[j][a]*(nx>=0?m->iD[a]*(m->mp[nx]+cnt(m,a,nx)):1))
   for(int t=0;t<m->c[j];t++)T+=W(m->L[j][t]);
   double u=rnd(m)*T-wn;int i;
   if(u<0){double v=rnd(m)*m->tn[j];i=0;for(;i<j-1;i++){v-=m->nm[j][i];if(v<0)break;}o[2*k]=-1;o[2*k+1]=j;k++;nx=-1;}
   else{int a=m->L[j][m->c[j]-1];for(int t=0;t<m->c[j];t++){int b=m->L[j][t];u-=W(b);if(u<0){a=b;break;}}o[2*k]=a;o[2*k+1]=j;k++;nx=a;i=j-wl[a];}
   j=i;}
  ol[z]=k;}}
