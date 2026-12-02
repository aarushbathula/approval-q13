#include "common.hpp"
bool sm_pair(uint32_t src,uint32_t dst,uint32_t cx){return !((src&cx)&&!(dst&cx))&&!(!(src&~cx)&&(dst&~cx));}
bool broken_jr_strict(const vector<int>&p,int w,int m,int k){for(int c=0;c<m;++c){int z=0;for(int a:p)z+=!(a&w)&&(a>>c&1);if(z*k>(int)p.size())return false;}return true;}
bool broken_sm_some(uint32_t src,uint32_t dst,uint32_t cx){return !(!(src&~cx)&&(dst&~cx));}
bool broken_sm_every(uint32_t src,uint32_t dst,uint32_t cx){return !((src&cx)&&!(dst&cx));}
bool broken_price_funding(const vector<int>&p,int w,int m){ // Forget winner receipt: zero payments and sufficiently small b pass all remaining constraints.
 Q b(1,p.size());for(int c=0;c<m;++c)if(!(w>>c&1)){Q total;for(int a:p)if(a>>c&1)total=total+b;if(total>Q(1))return false;}return true;}
bool broken_price_residual(const vector<int>&p,int w,int m,const Price&z){vector<Q>s(p.size()),r(m);for(int e=0;e<(int)z.edges.size();++e){auto[i,c]=z.edges[e];Q v=z.x[e+1];if(v<Q(0)||(!(p[i]>>c&1)&&v!=Q(0)))return false;s[i]=s[i]+v;r[c]=r[c]+v;}for(Q v:s)if(v>z.x[0])return false;for(int c=0;c<m;++c)if(r[c]!=Q(w>>c&1))return false;return z.x[0]>Q(0);}
bool broken_pareto(const vector<int>&p,int w,const vector<int>&ws){for(int v:ws){bool all_strict=true;for(int a:p)all_strict&=pc(a&v)>pc(a&w);if(all_strict)return false;}return true;}
int main(){int checks=0;auto caught=[&](string name,bool actual,bool broken){if(actual||!broken)throw runtime_error("nonvacuity failed: "+name);cout<<name<<": handmade violation rejected; deliberately broken implementation accepted and caught\n";++checks;};
// JR mutant uses strict threshold; EJR mutant tests l=1 only.
caught("JR threshold",rep({1,0},6,3,2,false),broken_jr_strict({1,0},6,3,2));
caught("EJR higher cohesiveness",rep({3,3},5,3,2,true),rep({3,3},5,3,2,false));
// SM mutant drops the some clause / drops the every clause.
caught("SM some",sm_pair(3,2,1),broken_sm_some(3,2,1));caught("SM every",sm_pair(1,3,1),broken_sm_every(1,3,1));
// Price feasibility mutant omits winner funding; validator mutant omits residual check.
Price z;caught("price LP unsupported winner",price({1,1},3,2,z),broken_price_funding({1,1},3,2));
Price residual;residual.edges={{0,0},{1,0}};residual.x={Q(2),Q(1),Q(0)};caught("price certificate residual",price_valid({3,3},1,2,residual),broken_price_residual({3,3},1,2,residual));
// Pareto mutant demands every voter strictly improves; indifferent voter prevents detection.
caught("Pareto weak improvement",pareto({1,0},2,committees(2,1)),broken_pareto({1,0},2,committees(2,1)));
// Exact LP mutant discards the negative-RHS row.
vector<Q>x;LP lp({{Q(1)},{Q(-1)}},{Q(0),Q(-1)},{Q(0)});LP mutant({{Q(1)}},{Q(0)},{Q(0)});caught("exact simplex infeasible",lp.solve(x),mutant.solve(x));
// Independently compare group enumeration with candidate-subset representation predicate.
mt19937 rng(419);for(int j=0;j<10000;++j){vector<int>p(4);for(int&a:p)a=rng()%16;int w=committees(4,2)[rng()%6];for(bool ejr:{false,true}){bool ok=true;for(int xx=1;xx<16;++xx){int l=pc(xx),bad=0;if(l>(ejr?2:1))continue;for(int a:p)bad+=((a&xx)==xx&&pc(a&w)<l);if(bad*2>=l*4)ok=false;}if(ok!=rep(p,w,4,2,ejr))throw runtime_error("representation mismatch");}}
cout<<checks<<" negative controls passed; 20000 direct-group/subset cross-checks passed seed=419\n";}
