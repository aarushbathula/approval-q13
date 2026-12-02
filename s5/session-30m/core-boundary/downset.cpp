// Exhaustive labelled approval-subset downsets with exact topological EVERY propagation.
// Ballots and committees are candidate bitmasks. Profiles use d-bit coordinates
// for the approvals present in the selected top, so every subset is represented.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <vector>
using namespace std;
using Clock = chrono::steady_clock;
int main(int argc,char** argv){
 if(argc!=8 && argc<10){cerr<<"usage: n m k cases approvals seed seconds [dump-file top-ballot...]\n";return 2;}
 int n=atoi(argv[1]),m=atoi(argv[2]),k=atoi(argv[3]),cases=atoi(argv[4]),d=atoi(argv[5]),seed=atoi(argv[6]);
 bool fixed=argc>8; if(fixed && argc!=9+n) return 2; ofstream dump; if(fixed) dump.open(argv[8]);
 double seconds=atof(argv[7]);
 if(n<1||m<1||m>8||k<1||k>m||d<0||d>20||d>n*m) return 2;
 vector<int> ws;for(int w=0;w<(1<<m);++w) if(__builtin_popcount((unsigned)w)==k) ws.push_back(w);
 int q=(n+k-1)/k; mt19937 rng(seed); auto start=Clock::now(); long long checked=0, hall_failures=0; int done=0; string status="pass"; vector<int> witness, witness_top, survivors, eligible, hall_profile, hall_top; int witness_core=0,witness_force=0,witness_u=0,hall_core=0,hall_subset=0; double elapsed=0;
 vector<int> perm(n*m);iota(perm.begin(),perm.end(),0);
 vector<uint32_t> order(1u<<d);iota(order.begin(),order.end(),0u);
 stable_sort(order.begin(),order.end(),[](unsigned a,unsigned b){return __builtin_popcount(a)<__builtin_popcount(b);});
 for(int trial=0;trial<cases;++trial){
  elapsed=chrono::duration<double>(Clock::now()-start).count(); if(elapsed>=seconds){status="timeout";break;}
  shuffle(perm.begin(),perm.end(),rng); vector<int> pos;
  if(fixed){for(int i=0;i<n;++i){int b=atoi(argv[9+i]);if(b<0||b>=(1<<m))return 2;for(int c=0;c<m;++c)if(b&(1<<c))pos.push_back(i*m+c);}if((int)pos.size()!=d)return 2;}
  else {pos.assign(perm.begin(),perm.begin()+d);sort(pos.begin(),pos.end());}
  vector<int> top(n,0);for(int p:pos)top[p/m]|=1<<(p%m);
  vector<uint32_t> userbits(n,0);for(int j=0;j<d;++j)userbits[pos[j]/m]|=1u<<j;
  vector<int> force(1u<<d,0), ballots(n);
  for(unsigned id:order){
   for(int i=0;i<n;++i) ballots[i]=0;
   for(int j=0;j<d;++j)if(id&(1u<<j))ballots[pos[j]/m]|=1<<(pos[j]%m);
   vector<int> jr, win;
   for(int w:ws){bool ok=true; for(int c=0;c<m&&ok;++c){int count=0;for(int b:ballots)count+=bool(b&(1<<c))&&!bool(b&w);if(count>=q)ok=false;}if(ok){jr.push_back(w);if((w&force[id])==force[id])win.push_back(w);}}
   ++checked;
   if(win.empty()){status="empty";witness=ballots;witness_top=top;eligible=jr;witness_force=force[id];break;}
   int core=(1<<m)-1;for(int w:win)core&=w;
   if(fixed){dump<<id<<' '<<force[id]<<' '<<core;for(int w:win)dump<<' '<<w;dump<<'\n';}
   for(int sub=core;sub;sub=(sub-1)&core){int covered=0;for(int b:ballots)covered+=bool(b&sub);if(covered<q*__builtin_popcount((unsigned)sub)){++hall_failures;if(hall_profile.empty()){hall_profile=ballots;hall_top=top;hall_core=core;hall_subset=sub;}break;}}
   int u=0;for(int b:ballots)u+=!(b&core);
   if(u>=q*(k-__builtin_popcount((unsigned)core)+1)){
    status="coverage-failure";witness=ballots;witness_top=top;survivors=win;eligible=jr;witness_core=core;witness_force=force[id];witness_u=u;break;
   }
   for(int i=0;i<n;++i){
    unsigned allowed=userbits[i]&~id;unsigned good=0;
    for(int j=0;j<d;++j)if((allowed&(1u<<j))&&(core&(1<<(pos[j]%m))))good|=1u<<j;
    for(unsigned sub=good;sub;sub=(sub-1)&good){int added=0;for(int j=0;j<d;++j)if(sub&(1u<<j))added|=1<<(pos[j]%m);force[id|sub]|=added|(core&ballots[i]);}
   }
  }
  if(status!="pass")break;
  ++done; if(done%10==0 || done==cases) cerr<<"case "<<done<<"/"<<cases<<" profiles="<<checked<<"\n";
 }
 elapsed=chrono::duration<double>(Clock::now()-start).count();
 auto arr=[](const vector<int>& v){cout<<'[';for(size_t i=0;i<v.size();++i){if(i)cout<<',';cout<<v[i];}cout<<']';};
 cout<<"{\"n\":"<<n<<",\"m\":"<<m<<",\"k\":"<<k<<",\"q\":"<<q<<",\"approvals\":"<<d<<",\"cases_complete\":"<<done<<",\"profiles_checked\":"<<checked<<",\"status\":\""<<status<<"\",\"wall_seconds\":"<<elapsed<<",\"top\":";arr(witness_top);cout<<",\"profile\":";arr(witness);cout<<",\"forced\":"<<witness_force<<",\"core\":"<<witness_core<<",\"unrepresented\":"<<witness_u<<",\"jr_committees\":";arr(eligible);cout<<",\"survivors\":";arr(survivors);cout<<",\"hall_failures\":"<<hall_failures<<",\"hall_profile\":";arr(hall_profile);cout<<",\"hall_top\":";arr(hall_top);cout<<",\"hall_core\":"<<hall_core<<",\"hall_subset\":"<<hall_subset<<"}\n";
}
