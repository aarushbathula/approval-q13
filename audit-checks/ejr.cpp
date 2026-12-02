// EJR chains: random profiles; DP over subset lattice
#include <cstdio>
#include <cstdlib>
#include <ctime>
#include <vector>
#include <set>
#include <map>
#include <algorithm>
#include <functional>
#include <unordered_map>
#include <random>
#include <utility>
using namespace std; int main(int c,char**v){int n=atoi(v[1]),m=atoi(v[2]);int secs=atoi(v[3]);mt19937 r(7);long cnt=0,bad=0,adj=0;auto t0=time(0);int F=1<<m;double best=1;
 while(time(0)-t0<secs){cnt++;vector<int>A(n);int style=r()%4;double p=.2+.6*(r()%1000)/1000.;int tp=2+r()%min(n,8);vector<int> base(tp);for(auto&b:base){b=0;for(int x=0;x<m;x++)if((r()%1000)/1000.<p)b|=1<<x;}
  for(auto&a:A){if(style<2)a=base[r()%tp];else{a=0;for(int x=0;x<m;x++)if((r()%1000)/1000.<p)a|=1<<x;}}
  vector<char> reach(F,0);reach[0]=1;bool ok=true;vector<int> layer={0};
  for(int k=1;k<=m&&ok;k++){vector<int> nx;set<int> s;for(int W:layer)for(int x=0;x<m;x++)if(!(W>>x&1))s.insert(W|1<<x);
   for(int W:s){bool g=true;for(int T=1;T<F&&g;T++){int l=__builtin_popcount(T);if(l>k)continue;int q=0;for(int a:A)if((a&T)==T&&__builtin_popcount(a&W)<l)q++;if(q*k>=l*n&&q>0)g=false;}if(g)nx.push_back(W);}
   layer=nx;if(layer.empty())ok=false;}
  if(!ok){bad++;if(bad<=1){printf("NO CHAIN:");for(int a:A)printf(" %d",a);puts("");}}}
 printf("EJR chain n=%d m=%d profiles=%ld no-chain=%ld\n",n,m,cnt,bad);fflush(stdout);}
