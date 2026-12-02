// PMMS common bivalued, n=3 exhaustive over column-type multisets; values in {b,a}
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
using namespace std; int n,m; 
int main(int c,char**v){ n=atoi(v[1]);m=atoi(v[2]);int a=atoi(v[3]),b=atoi(v[4]);
 int T=1<<n; // mu[h][l] : best min split of h high and l low
 vector<vector<int>> mu(m+1,vector<int>(m+1,0)); for(int h=0;h<=m;h++)for(int l=0;h+l<=m;l++){int best=0,tot=h*a+l*b;for(int x=0;x<=h;x++)for(int y=0;y<=l;y++){int s=x*a+y*b;best=max(best,min(s,tot-s));}mu[h][l]=best;}
 long cnt=0,bad=0; vector<int> col;
 vector<int> H(n*n),L(n*n);
 function<bool(int,vector<int>&,vector<int>&)> alloc; 
 function<bool()> exists=[&]{ // brute over allocations by type counts: assign counts of each type to agents
   vector<int> ct(T,0); for(int x:col)ct[x]++; vector<vector<int>> hi(n,vector<int>(n,0)); vector<int> sz(n,0);
   function<bool(int)> rec=[&](int t)->bool{ if(t==T){ for(int i=0;i<n;i++){int vi=hi[i][i]*a+(sz[i]-hi[i][i])*b; for(int j=0;j<n;j++)if(j!=i){int h=hi[i][i]+hi[i][j];int l=sz[i]+sz[j]-h; if(vi<mu[h][l])return false;}} return true;}
     function<bool(int,int)> dist=[&](int ag,int left)->bool{ if(ag==n-1){ sz[ag]+=left; for(int i=0;i<n;i++)if(t>>i&1)hi[i][ag]+=left; bool r=rec(t+1); sz[ag]-=left; for(int i=0;i<n;i++)if(t>>i&1)hi[i][ag]-=left; return r;}
       for(int x=0;x<=left;x++){ sz[ag]+=x; for(int i=0;i<n;i++)if(t>>i&1)hi[i][ag]+=x; bool r=dist(ag+1,left-x); sz[ag]-=x; for(int i=0;i<n;i++)if(t>>i&1)hi[i][ag]-=x; if(r)return true;} return false;};
     return dist(0,ct[t]); }; return rec(0);};
 function<void(int)> gen=[&](int s){ if((int)col.size()==m){cnt++; if(!exists()){bad++; if(bad<=1){printf("COUNTEREXAMPLE types:");for(int x:col)printf(" %d",x);puts("");}}return;} for(int t=s;t<T;t++){col.push_back(t);gen(t);col.pop_back();}}; gen(0);
 printf("PMMS n=%d m=%d a/b=%d/%d profiles=%ld without PMMS=%ld\n",n,m,a,b,cnt,bad);fflush(stdout);}
