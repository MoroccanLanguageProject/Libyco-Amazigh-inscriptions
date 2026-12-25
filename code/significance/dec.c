// Exact decoder: bigram word model over consonant skeletons, no beam, no cap on words per skeleton,
// with an optional channel for unknown words and names.
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#define ML 40
#define NEG -1e18
typedef struct{int V;double mu;double*lp1;double*D;            // log(mu*P1), log(count+mu); index V = <s>
 int*hs;int*hw;int nh;uint64_t*hk;int*hn;                       // hash skeleton -> words
 int*po;int*pa;float*pc;                                        // predecessors of each word, sorted
 double cb[32][32];double leps,l1e;                             // letter model, log eps, log(1-eps)
 double*val[ML];int*st[ML];int*bk[ML];int*bi[ML];int stamp;}M;
static uint64_t key(const uint8_t*s,int n){uint64_t k=1;for(int i=0;i<n;i++)k=k*37+s[i]+1;return k*0x9E3779B97F4A7C15ULL;}
M*mk(int V,double mu,double*lp1,double*D,const uint8_t*sk,const int*so,int*po,int*pa,float*pc,double*cb){
 M*m=calloc(1,sizeof(M));m->V=V;m->mu=mu;
 m->lp1=malloc(8*V);memcpy(m->lp1,lp1,8*V);m->D=malloc(8*(V+1));memcpy(m->D,D,8*(V+1));
 m->po=malloc(4*(V+1));memcpy(m->po,po,4*(V+1));m->pa=malloc(4*(po[V]+1));memcpy(m->pa,pa,4*po[V]);m->pc=malloc(4*(po[V]+1));memcpy(m->pc,pc,4*po[V]);
 memcpy(m->cb,cb,sizeof(m->cb));
 int nh=1;while(nh<4*V)nh*=2;m->nh=nh;m->hk=calloc(nh,8);m->hn=calloc(nh,4);m->hs=calloc(nh,4);m->hw=malloc(4*V);
 int*slot=malloc(4*V);
 for(int w=0;w<V;w++){int n=so[w+1]-so[w];slot[w]=-1;if(!n||n>=ML)continue;uint64_t k=key(sk+so[w],n);int h=k>>32&(nh-1);while(m->hn[h]&&m->hk[h]!=k)h=(h+1)&(nh-1);m->hk[h]=k;m->hn[h]++;slot[w]=h;}
 int o=0;for(int h=0;h<nh;h++){m->hs[h]=o;o+=m->hn[h];m->hn[h]=m->hn[h]?-m->hn[h]:0;}
 int*f=calloc(nh,4);for(int w=0;w<V;w++)if(slot[w]>=0)m->hw[m->hs[slot[w]]+f[slot[w]]++]=w;for(int h=0;h<nh;h++)m->hn[h]=-m->hn[h];free(f);free(slot);
 for(int i=0;i<ML;i++){m->val[i]=malloc(8*(V+2));m->st[i]=calloc(V+2,4);m->bk[i]=malloc(4*(V+2));m->bi[i]=malloc(4*(V+2));}
 m->leps=NEG;m->l1e=0;return m;}
void seteps(M*m,double e){if(e<=0){m->leps=NEG;m->l1e=0;}else{m->leps=log(e);m->l1e=log(1-e);}}
// word ids: 0..V-1 words, V start, V+1 unknown
double decode(M*m,const uint8_t*s,int n,int*out,int*olen){
 int V=m->V,S=++m->stamp;static __thread int*L[ML];static __thread int cap=0;
 if(cap<V+2){for(int i=0;i<ML;i++)L[i]=realloc(L[i],4*(V+2));cap=V+2;}
 int c[ML]={0};double lmu=log(m->mu);
 m->val[0][V]=0;m->st[0][V]=S;L[0][c[0]++]=V;
 for(int i=0;i<n;i++){ if(!c[i])continue;
  double b1=NEG,b0=NEG;int a1=-1,a0=-1;
  for(int q=0;q<c[i];q++){int a=L[i][q];double v=m->val[i][a];if(v>b0){b0=v;a0=a;}double d=v-(a==V+1?lmu:m->D[a]);if(d>b1){b1=d;a1=a;}}
  for(int j=i+1;j<=n;j++){
   uint64_t k=key(s+i,j-i);int h=k>>32&(m->nh-1);while(m->hn[h]&&m->hk[h]!=k)h=(h+1)&(m->nh-1);
   for(int q=0;q<m->hn[h];q++){int b=m->hw[m->hs[h]+q];double e=m->lp1[b];double v=b1+e;int ba=a1;
    int p0=m->po[b],p1=m->po[b+1];
    if(p1>p0){double P=exp(e);
     if(p1-p0<4*c[i]){for(int p=p0;p<p1;p++){int a=m->pa[p];if(m->st[i][a]==S){double x=m->val[i][a]-m->D[a]+log(m->pc[p]+P);if(x>v){v=x;ba=a;}}}}
     else for(int t=0;t<c[i];t++){int a=L[i][t];if(a>V)continue;int lo=p0,hi=p1;while(lo<hi){int md=(lo+hi)/2;if(m->pa[md]<a)lo=md+1;else hi=md;}if(lo<p1&&m->pa[lo]==a){double x=m->val[i][a]-m->D[a]+log(m->pc[lo]+P);if(x>v){v=x;ba=a;}}}}
    v+=m->l1e;
    if(m->st[j][b]!=S){m->st[j][b]=S;L[j][c[j]++]=b;m->val[j][b]=NEG;}
    if(v>m->val[j][b]){m->val[j][b]=v;m->bk[j][b]=ba;m->bi[j][b]=i;}}
   if(m->leps>NEG&&j-i>=2){double v=b0+m->leps+m->cb[31][s[i]];for(int t=i;t<j-1;t++)v+=m->cb[s[t]][s[t+1]];v+=m->cb[s[j-1]][31];int b=V+1;
    if(m->st[j][b]!=S){m->st[j][b]=S;L[j][c[j]++]=b;m->val[j][b]=NEG;}
    if(v>m->val[j][b]){m->val[j][b]=v;m->bk[j][b]=a0;m->bi[j][b]=i;}}
  }}
 double r=NEG;int w=-1;for(int q=0;q<c[n];q++)if(m->val[n][L[n][q]]>r){r=m->val[n][L[n][q]];w=L[n][q];}
 if(out){int k=0,j=n;while(w>=0&&w!=V){out[2*k]=w;out[2*k+1]=j;k++;int nw=m->bk[j][w],nj=m->bi[j][w];w=nw;j=nj;}*olen=k;}
 return r<-1e17?-999:r;}
void many(M*m,const uint8_t*s,int n,int N,double*o){for(int i=0;i<N;i++)o[i]=decode(m,s+(long)i*n,n,0,0);}
