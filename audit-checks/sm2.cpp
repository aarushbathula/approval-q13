// necessary-condition search: forced sets from predecessors (recursive depth d) must fit in one JR committee
#include <cstdio>
#include <cstdlib>
#include <ctime>
#include <vector>
#include <random>
using namespace std; int n,m,k,ver,F; vector<int> Ws; typedef vector<int> V;
bool jr(const V&p,int W){for(int c=0;c<m;c++)if(!(W>>c&1)){int q=0;for(int b:p)if((b>>c&1)&&!(b&W))q++;if(q*k>=n)return false;}return true;}
// returns list of surviving committees at profile p given depth
vector<int> R(const V&p,int d){ vector<int> J; for(int W:Ws) if(jr(p,W)) J.push_back(W); if(d==0||J.empty()) return J; int G=0;
 for(int i=0;i<n;i++){ bool dup=false; for(int t=0;t<i;t++) if(p[t]==p[i]) dup=true; if(dup) continue; int D=p[i]; for(int Y=D;Y;Y=(Y-1)&D){ if(__builtin_popcount(Y)>k) continue; V a=p; a[i]=D&~Y; vector<int> r=R(a,d-1); if(r.empty()) return {}; int I=F-1; for(int W:r) I&=W; if((I&Y)==Y) G|= Y | (ver? (I&a[i]):0); } }
 vector<int> o; for(int W:J) if((W&G)==G) o.push_back(W); return o; }
int main(int c,char**v){ n=atoi(v[1]);m=atoi(v[2]);k=atoi(v[3]);ver=atoi(v[4]);int d=atoi(v[5]);int secs=atoi(v[6]);F=1<<m; for(int W=0;W<F;W++) if(__builtin_popcount(W)==k) Ws.push_back(W);
 mt19937 r(atoi(v[7])); long cnt=0,narrow=0; auto t0=time(0); while(time(0)-t0<secs){ V p(n); int big=1+r()%2; for(int i=0;i<n;i++){ int s= i<big? 2+r()%3:1+(r()%3==0); p[i]=0; for(int t=0;t<s;t++) p[i]|=1<<(r()%m);} cnt++; auto a=R(p,d); size_t j=0; for(int W:Ws) if(jr(p,W)) j++; if(a.size()<j) narrow++; if(a.empty()){ printf("IMPOSSIBILITY WITNESS n=%d m=%d k=%d ver=%d depth=%d:",n,m,k,ver,d); for(int b:p){printf(" {");for(int x=0;x<m;x++)if(b>>x&1)printf("%c",'a'+x);printf("}");} puts(""); return 0;} }
 printf("n=%d m=%d k=%d %s depth=%d profiles=%ld narrowed=%ld no witness\n",n,m,k,ver?"BOOK":"SF19",d,cnt,narrow);}
