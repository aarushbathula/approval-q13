#include "common.hpp"
int main(){ios::sync_with_stdio(false);int n,m,k,w;while(cin>>n>>m>>k>>w){vector<int>p(n);for(int&a:p)cin>>a;Price z;cout<<(price(p,w,m,z)?1:0)<<'\n'<<flush;}}
