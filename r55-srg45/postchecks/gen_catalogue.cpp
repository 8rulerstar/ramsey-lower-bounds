// Generates all (s,t,n)-graphs up to isomorphism (no K_s, no independent t-set) for n = 1..N,
// one vertex at a time; isomorphic copies are removed by an exact canonical form.
// It does not read a catalogue while generating. A catalogue can be given for comparison only.
// Build: g++ -O2 -o gen_catalogue gen_catalogue.cpp
// Usage: ./gen_catalogue s t N [n:graph6_file ...]   (N <= 11; the file must be unzipped graph6)
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <vector>
#include <algorithm>
#include <cstring>
#include <string>
using namespace std; typedef uint64_t u; int n; struct G{uint16_t a[11];};
static u best; static int nb;
static int refine(const G&g,int*c){int k=0;{int m=0;for(int i=0;i<n;i++)m|=1<<c[i];k=__builtin_popcount(m);}
 while(1){u s[11],t[11];for(int i=0;i<n;i++){u x=(u)c[i]<<44;for(int m=g.a[i];m;m&=m-1)x+=1ull<<(4*c[__builtin_ctz(m)]);s[i]=t[i]=x;}
  sort(t,t+n);int q=unique(t,t+n)-t;for(int i=0;i<n;i++)c[i]=lower_bound(t,t+q,s[i])-t;if(q==k)return k;k=q;}}
static void rec(const G&g,int*c){int k=refine(g,c);if(k==n){int p[11];for(int i=0;i<n;i++)p[c[i]]=i;u x=0;for(int j=1;j<n;j++)for(int i=0;i<j;i++)x=x*2+(g.a[p[j]]>>p[i]&1);
  if(x<best){best=x;nb=1;}else if(x==best)nb++;return;}
 int cnt[11]={0};for(int i=0;i<n;i++)cnt[c[i]]++;int q=0;while(cnt[q]<2)q++;
 for(int v=0;v<n;v++)if(c[v]==q){int d[11];for(int i=0;i<n;i++)d[i]=c[i]+(c[i]>q||(c[i]==q&&i!=v));rec(g,d);}}
static u canon(const G&g){int c[11]={0};best=~0ull;nb=0;rec(g,c);return best;}
static G dec(u x,int m){G g;memset(&g,0,sizeof g);for(int j=m-1;j>0;j--)for(int i=j-1;i>=0;i--){if(x&1){g.a[i]|=1<<j;g.a[j]|=1<<i;}x>>=1;}return g;}
int main(int c,char**v){int s=atoi(v[1]),t=atoi(v[2]),N=atoi(v[3]);vector<u> L={0};
 for(n=2;n<=N;n++){vector<u> M;double lab=0;int m=n-1;for(u x:L){G g=dec(x,m);
   vector<int> K,I;for(int S=0;S<1<<m;S++){int pc=__builtin_popcount(S);if(pc!=s-1&&pc!=t-1)continue;bool k=1,i=1;for(int z=S;z;z&=z-1){int b=__builtin_ctz(z);if((g.a[b]&S)!=(S&~(1<<b)))k=0;if(g.a[b]&S)i=0;}
     if(k&&pc==s-1)K.push_back(S);if(i&&pc==t-1)I.push_back(S);}
   for(int S=0;S<1<<m;S++){bool ok=1;for(int k:K)if((k&S)==k){ok=0;break;}if(ok)for(int i:I)if(!(i&S)){ok=0;break;}if(!ok)continue;
     G h=g;h.a[m]=S;for(int z=S;z;z&=z-1)h.a[__builtin_ctz(z)]|=1<<m;M.push_back(canon(h));}}
  size_t raw=M.size();sort(M.begin(),M.end());M.erase(unique(M.begin(),M.end()),M.end());L.swap(M);
  printf("n=%d classes %zu (extensions %zu)\n",n,L.size(),raw);fflush(stdout);
  string f="/dev/null";for(int a=4;a<c;a++){int fn=atoi(v[a]);char*p=strchr(v[a],':');if(p&&fn==n)f=p+1;}
  if(f!="/dev/null"){FILE*F=fopen(f.c_str(),"r");char b[256];vector<u> C;while(fgets(b,256,F)){if(b[0]-63!=n)continue;G g;memset(&g,0,sizeof g);int k=0;for(int j=1;j<n;j++)for(int i=0;i<j;i++,k++)if((b[1+k/6]-63)>>(5-k%6)&1){g.a[i]|=1<<j;g.a[j]|=1<<i;}C.push_back(canon(g));}
   size_t r=C.size();sort(C.begin(),C.end());C.erase(unique(C.begin(),C.end()),C.end());vector<u> D;set_symmetric_difference(C.begin(),C.end(),L.begin(),L.end(),back_inserter(D));
   printf("  catalogue lines %zu distinct %zu symmetric difference %zu\n",r,C.size(),D.size());
   if(n==11){int e[56]={0};for(u x:L)e[__builtin_popcountll(x)]++;for(int i=24;i<=30;i++)printf("  e=%d: %d\n",i,e[i]);}}
 }}
