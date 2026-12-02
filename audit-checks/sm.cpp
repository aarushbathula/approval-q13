// greatest fixpoint for support monotonicity w/o additional voters + JR/PJR/EJR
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
using namespace std; typedef unsigned long long u64; typedef vector<unsigned char> V;
int n,m,k,ver,ax; vector<int> Ws;
bool good(const V&p,int W){ // ax 1 JR 2 PJR 3 EJR
 int lmax= ax==1?1:k;
 for(int l=1;l<=lmax;l++) for(int T=1;T<(1<<m);T++) if(__builtin_popcount(T)==l){
   int cnt=0,un=0; vector<int> app; for(auto b:p) if((b&T)==T){ if(ax!=2){ if(__builtin_popcount(b&W)<l) cnt++; } else app.push_back(b&W);}
   if(ax!=2){ if(cnt*k>=l*n) return false; }
   else { // exists S subset of supporters with size>=l n/k and |union|<l
     for(int U=0;U<(1<<m);U++) if((U&W)==U && __builtin_popcount(U)<l){int c=0;for(int a:app) if((a&~U)==0)c++; if(c*k>=l*n) return false;} }
 } return true;}
int main(int c,char**v){ n=atoi(v[1]);m=atoi(v[2]);k=atoi(v[3]);ver=atoi(v[4]);ax=atoi(v[5]);
 for(int W=0;W<(1<<m);W++) if(__builtin_popcount(W)==k) Ws.push_back(W); int nw=Ws.size();
 vector<V> P; V cur; function<void(int)> rec=[&](int s){ if((int)cur.size()==n){P.push_back(cur);return;} for(int b=s;b<(1<<m);b++){cur.push_back(b);rec(b);cur.pop_back();}}; rec(0);
 auto key=[&](const V&p){u64 x=0;for(auto b:p)x=x*(1<<m)+b;return x;};
 unordered_map<u64,int> id; id.reserve(P.size()*2); for(int i=0;i<(int)P.size();i++) id[key(P[i])]=i;
 vector<unsigned> A(P.size(),0); for(int i=0;i<(int)P.size();i++) for(int w=0;w<nw;w++) if(good(P[i],Ws[w])) A[i]|=1u<<w;
 long empt0=0; for(auto a:A) if(!a) empt0++;
 auto has=[&](unsigned a){return a;}; vector<unsigned> sup(1<<m,0); for(int X=0;X<(1<<m);X++) for(int w=0;w<nw;w++) if((Ws[w]&X)==X) sup[X]|=1u<<w;
 auto inter=[&](unsigned a){int I=(1<<m)-1; for(int w=0;w<nw;w++) if(a>>w&1) I&=Ws[w]; return I;};
 // transitions stored if small
 int it=0; long kills=0; bool ch=true; int dead=-1;
 vector<V> bal(P.size());
 while(ch&&dead<0){ ch=false; it++; for(int i=0;i<(int)P.size()&&dead<0;i++){ V&p=P[i]; int full=(1<<m)-1;
   for(int j=0;j<n&&dead<0;j++){ if(j&&p[j]==p[j-1]) continue; int B=p[j]; int cmp=full&~B;
     for(int Y=cmp;Y;Y=(Y-1)&cmp){ if(__builtin_popcount(Y)>k) continue; V q=p; q[j]=B|Y; sort(q.begin(),q.end()); int t=id[key(q)];
       for(int w=0;w<nw;w++) if((A[i]>>w&1)&&(Ws[w]&Y)==Y){ int X= ver? (Y|(Ws[w]&B)):Y; if(!(A[t]&sup[X])){A[i]&=~(1u<<w);kills++;ch=true;} }
       if(!A[i]){dead=i;break;}
       int I=inter(A[i]); if((I&Y)==Y){ int X= ver? (Y|(I&B)):Y; unsigned na=A[t]&sup[X]; if(na!=A[t]){kills+=__builtin_popcount(A[t]^na);A[t]=na;ch=true; if(!na){dead=t;break;}} }
     } } } }
 printf("n=%d m=%d k=%d %s %s profiles=%zu iters=%d kills=%ld initially-empty=%ld -> %s",n,m,k,ver?"BOOK":"SF19",ax==1?"JR":ax==2?"PJR":"EJR",P.size(),it,kills,empt0,dead>=0?"IMPOSSIBLE":"compatible"); if(dead>=0){printf(" at profile:");for(int b:P[dead]){printf(" {");for(int x=0;x<m;x++)if(b>>x&1)printf("%c",'a'+x);printf("}");}} puts(""); fflush(stdout);}
