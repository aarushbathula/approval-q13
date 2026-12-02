#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <random>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;

// Exact EVERY-only backward pruning for labelled candidates and anonymous voters.
// J(p) is a bitset of JR committees. Recurrence uses every predecessor from
// deleting one or more approvals of one voter, and the book's overlap rule.
int n, m, k, version, depth_limit; vector<int> committees;
unordered_map<string,uint64_t> cache;
long long calls=0;
string key(const vector<int>& p,int d) { string s(1,char(d)); for (int b:p) s.push_back(char(b)); return s; }
uint64_t jr(const vector<int>& p) {
    uint64_t out=0;
    for (int j=0;j<(int)committees.size();j++) {
        int W=committees[j]; bool ok=true;
        for(int c=0;c<m;c++) { int z=0; for(int b:p) if((b&(1<<c)) && !(b&W)) z++;
            if(z*k>=n){ok=false;break;} }
        if(ok) out|=1ULL<<j;
    }
    return out;
}
int intersection(uint64_t r) { int I=(1<<m)-1; for(int j=0;j<(int)committees.size();j++) if(r&(1ULL<<j)) I &= committees[j]; return I; }
uint64_t prune(vector<int> p,int d) {
    calls++; sort(p.begin(),p.end()); string id=key(p,d); auto hit=cache.find(id); if(hit!=cache.end())return hit->second;
    uint64_t initial=jr(p); if(!d || !initial){cache[id]=initial;return initial;} int force=0;
    for(int i=0;i<n;i++) { if(i && p[i]==p[i-1]) continue; int D=p[i];
        for(int Y=D;Y;Y=(Y-1)&D) { if(__builtin_popcount((unsigned)Y)>k)continue;
            vector<int> a=p; a[i]=D&~Y; uint64_t prior=prune(a,d-1); if(!prior){cache[id]=0;return 0;}
            int I=intersection(prior); if((I&Y)==Y) force |= Y | (version ? (I & a[i]) : 0);
        }
    }
    uint64_t r=initial; for(int j=0;j<(int)committees.size();j++) if((committees[j]&force)!=force) r &= ~(1ULL<<j);
    cache[id]=r; return r;
}
void print_profile(const vector<int>& p){for(int b:p){cout<<" {";for(int c=0;c<m;c++)if(b&(1<<c))cout<<char('a'+c);cout<<"}";}}
int main(int argc,char**argv){
    if(argc!=9){cerr<<"usage: n m k book depth seconds seed iterations\n";return 1;}
    n=atoi(argv[1]);m=atoi(argv[2]);k=atoi(argv[3]);version=atoi(argv[4]);depth_limit=atoi(argv[5]);int seconds=atoi(argv[6]);int seed=atoi(argv[7]);int iterations=atoi(argv[8]);
    if(n!=8||m<6||m>7||k!=4){cerr<<"expected n=8, 6<=m<=7, k=4\n";return 1;}
    for(int w=0;w<(1<<m);w++)if(__builtin_popcount((unsigned)w)==k)committees.push_back(w);
    mt19937 rng(seed); vector<int> base={1,1,2,2,4,4|8,4|16,4|32};
    vector<int> cur=base; int best=-1, curScore=-1, checked=0,narrowed=0; vector<int> bestp; uint64_t bestJ=0,bestR=0;
    auto start=chrono::steady_clock::now();
    for(int t=0;t<iterations;t++) {
        if(chrono::duration_cast<chrono::seconds>(chrono::steady_clock::now()-start).count()>=seconds)break;
        if(t%50==0){cur=base;curScore=-1; int mutations=rng()%8; while(mutations--){int i=rng()%n,c=rng()%m;cur[i]^=1<<c;}}
        vector<int> p=cur; int i=rng()%n,c=rng()%m; p[i]^=1<<c; sort(p.begin(),p.end());
        uint64_t J=jr(p), R=prune(p,depth_limit); int nj=__builtin_popcountll(J),nr=__builtin_popcountll(R); checked++; if(nr<nj)narrowed++;
        int forced=R?__builtin_popcount((unsigned)intersection(R)):m+1;
        int gain=R ? __builtin_popcount((unsigned)(intersection(R) & ~intersection(J))) : m+1;
        int score=100*gain+10*(nj-nr)-nr;
        if(score>best){best=score;bestp=p;bestJ=J;bestR=R;cout<<"best t="<<t<<" J="<<nj<<" R="<<nr<<" forced="<<forced<<" profile=";print_profile(p);cout<<endl;}
        if(!R){cout<<"OBSTRUCTION profile=";print_profile(p);cout<<endl;break;}
        if(score>=curScore || rng()%20==0){cur=p;curScore=score;}
        if(t%1000==0)cerr<<"search "<<t<<"/"<<iterations<<" cache="<<cache.size()<<"\n";
        if(cache.size()>3000000)cache.clear();
    }
    cout<<"SUMMARY n="<<n<<" m="<<m<<" k="<<k<<" book="<<version<<" depth="<<depth_limit<<" seed="<<seed<<" checked="<<checked<<" narrowed="<<narrowed<<" bestJ="<<__builtin_popcountll(bestJ)<<" bestR="<<__builtin_popcountll(bestR)<<" calls="<<calls<<"\n";
    cout<<"BEST";print_profile(bestp);cout<<"\n";
}
