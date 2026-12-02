#pragma once
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <functional>
#include <iostream>
#include <map>
#include <numeric>
#include <random>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
int pc(int x){return __builtin_popcount((unsigned)x);}
vector<int> committees(int m,int k){vector<int> w;for(int x=0;x<(1<<m);++x)if(pc(x)==k)w.push_back(x);return w;}
// Direct cohesive-group definition, including every nonempty voter subset.
bool rep(const vector<int>&p,int w,int m,int k,bool ejr){int n=p.size();for(int g=1;g<(1<<n);++g){int common=(1<<m)-1,best=0;for(int i=0;i<n;++i)if(g>>i&1){common&=p[i];best=max(best,pc(p[i]&w));}for(int l=1;l<=(ejr?k:1);++l)if(pc(g)*k>=l*n&&pc(common)>=l&&best<l)return false;}return true;}
struct Q{long long a,b;Q(long long x=0,long long y=1){if(!y)throw runtime_error("zero denominator");if(y<0)x=-x,y=-y;long long g=gcd(x,y);a=x/g;b=y/g;}static long long ck(__int128 x){if(x>INT64_MAX||x<INT64_MIN)throw runtime_error("exact rational overflow");return (long long)x;}friend Q operator+(Q x,Q y){long long g=gcd(x.b,y.b);return Q(ck((__int128)x.a*(y.b/g)+(__int128)y.a*(x.b/g)),ck((__int128)(x.b/g)*y.b));}friend Q operator-(Q x){return Q(-x.a,x.b);}friend Q operator-(Q x,Q y){return x+-y;}friend Q operator*(Q x,Q y){long long g=gcd(x.a,y.b),h=gcd(y.a,x.b);return Q(ck((__int128)(x.a/g)*(y.a/h)),ck((__int128)(x.b/h)*(y.b/g)));}friend Q operator/(Q x,Q y){return x*Q(y.b,y.a);}friend bool operator<(Q x,Q y){return (__int128)x.a*y.b<(__int128)y.a*x.b;}friend bool operator==(Q x,Q y){return x.a==y.a&&x.b==y.b;}friend bool operator!=(Q x,Q y){return !(x==y);}friend bool operator>(Q x,Q y){return y<x;}friend bool operator<=(Q x,Q y){return !(y<x);}string str()const{return to_string(a)+"/"+to_string(b);}};
// Two-phase tableau simplex. All pivots and sign tests are rational, no tolerances.
struct LP{int m,n;vector<int>B,N;vector<vector<Q>>D;LP(vector<vector<Q>> A,vector<Q>b,vector<Q>c):m(b.size()),n(c.size()),B(m),N(n+1),D(m+2,vector<Q>(n+2)){for(int i=0;i<m;++i)for(int j=0;j<n;++j)D[i][j]=A[i][j];for(int i=0;i<m;++i)B[i]=n+i,D[i][n]=-1,D[i][n+1]=b[i];for(int j=0;j<n;++j)N[j]=j,D[m][j]=-c[j];N[n]=-1;D[m+1][n]=1;}
void pivot(int r,int s){Q inv=Q(1)/D[r][s];for(int i=0;i<m+2;++i)if(i!=r&&D[i][s]!=Q(0)){Q factor=D[i][s]*inv;for(int j=0;j<n+2;++j)if(j!=s)D[i][j]=D[i][j]-D[r][j]*factor;}for(int j=0;j<n+2;++j)if(j!=s)D[r][j]=D[r][j]*inv;for(int i=0;i<m+2;++i)if(i!=r)D[i][s]=-D[i][s]*inv;D[r][s]=inv;swap(B[r],N[s]);}
bool simplex(int phase){int row=phase==1?m+1:m;for(int iter=0;;++iter){if(iter>10000)throw runtime_error("pivot limit");int s=-1;for(int j=0;j<=n;++j){if(phase==2&&N[j]==-1)continue;if(D[row][j]<Q(0)&&(s==-1||N[j]<N[s]))s=j;}if(s==-1)return true;int r=-1;for(int i=0;i<m;++i)if(D[i][s]>Q(0)){if(r==-1||D[i][n+1]/D[i][s]<D[r][n+1]/D[r][s]||(D[i][n+1]/D[i][s]==D[r][n+1]/D[r][s]&&B[i]<B[r]))r=i;}if(r==-1)return false;pivot(r,s);}}
bool solve(vector<Q>&x){int r=0;for(int i=1;i<m;++i)if(D[i][n+1]<D[r][n+1])r=i;if(D[r][n+1]<Q(0)){pivot(r,n);if(!simplex(1)||D[m+1][n+1]!=Q(0))return false;for(int i=0;i<m;++i)if(B[i]==-1){int s=-1;for(int j=0;j<=n;++j)if(D[i][j]!=Q(0)&&(s==-1||N[j]<N[s]))s=j;if(s!=-1)pivot(i,s);}}if(!simplex(2))throw runtime_error("unbounded LP");x.assign(n,Q(0));for(int i=0;i<m;++i)if(B[i]<n)x[B[i]]=D[i][n+1];return true;}};
bool pareto(const vector<int>&p,int w,const vector<int>&ws){for(int v:ws){bool dominates=true,strict=false;for(int a:p){int d=pc(a&v)-pc(a&w);if(d<0){dominates=false;break;}strict|=d>0;}if(dominates&&strict)return false;}return true;}
struct Price {vector<pair<int,int>>edges;vector<Q>x;};
bool price_valid(const vector<int>&p,int w,int m,const Price&z){if(z.x.size()!=z.edges.size()+1||!(z.x[0]>Q(0)))return false;vector<Q>spent(p.size()),received(m);for(int e=0;e<(int)z.edges.size();++e){auto [i,c]=z.edges[e];Q v=z.x[e+1];if(i<0||i>=(int)p.size()||c<0||c>=m||v<Q(0)||(!(p[i]>>c&1)&&v!=Q(0)))return false;spent[i]=spent[i]+v;received[c]=received[c]+v;}for(Q s:spent)if(s>z.x[0])return false;for(int c=0;c<m;++c){if(received[c]!=Q(w>>c&1))return false;if(!(w>>c&1)){Q u;for(int i=0;i<(int)p.size();++i)if(p[i]>>c&1)u=u+z.x[0]-spent[i];if(u>Q(1))return false;}}return true;}
bool price(const vector<int>&p,int w,int m,Price&z){z.edges.clear();for(int i=0;i<(int)p.size();++i)for(int c=0;c<m;++c)if((p[i]&w)>>c&1)z.edges.push_back({i,c});int nv=z.edges.size()+1;vector<vector<Q>>A;vector<Q>b;auto add=[&](vector<Q>r,Q rhs){A.push_back(r);b.push_back(rhs);};for(int i=0;i<(int)p.size();++i){vector<Q>r(nv);r[0]=-1;for(int e=0;e<(int)z.edges.size();++e)if(z.edges[e].first==i)r[e+1]=1;add(r,0);}for(int c=0;c<m;++c)if(w>>c&1){vector<Q>r(nv);for(int e=0;e<(int)z.edges.size();++e)if(z.edges[e].second==c)r[e+1]=1;add(r,1);for(Q&v:r)v=-v;add(r,-1);}else{vector<Q>r(nv);for(int i=0;i<(int)p.size();++i)if(p[i]>>c&1){r[0]=r[0]+Q(1);for(int e=0;e<(int)z.edges.size();++e)if(z.edges[e].first==i)r[e+1]=-1;}add(r,1);}LP lp(A,b,vector<Q>(nv));if(!lp.solve(z.x))return false;if(!price_valid(p,w,m,z))throw runtime_error("price certificate rejected");return true;}
