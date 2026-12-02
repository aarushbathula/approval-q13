// Every-only greatest JR correspondence, adapted from audit-checks/sm.cpp.
// Full anonymous profile domain. Compile: g++ -O3 -std=c++17 s5/constructive/every_fixed.cpp -o s5/constructive/every_fixed
// Run: s5/constructive/every_fixed N M K
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <functional>
#include <fstream>
#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;
using Profile = vector<unsigned char>;
using Bits = uint32_t;

int main(int argc, char** argv) {
    if (argc != 4 && argc != 5) return 2;
    int n=atoi(argv[1]), m=atoi(argv[2]), k=atoi(argv[3]);
    if (n<1 || m<1 || m>6 || k<1 || k>m || n*m>60) return 2;
    vector<int> ws;
    for (int w=0; w<(1<<m); ++w) if (__builtin_popcount((unsigned)w)==k) ws.push_back(w);
    if (ws.size()>32) return 2;
    vector<Profile> profiles;
    Profile cur;
    function<void(int)> enumerate = [&](int begin) {
        if ((int)cur.size()==n) { profiles.push_back(cur); return; }
        for (int b=begin; b<(1<<m); ++b) { cur.push_back(b); enumerate(b); cur.pop_back(); }
    };
    enumerate(0);
    auto key = [&](const Profile& p) { uint64_t out=0; for (int b:p) out=(out<<m)|b; return out; };
    unordered_map<uint64_t,int> id;
    id.reserve(profiles.size()*2);
    for (int i=0;i<(int)profiles.size();++i) id.emplace(key(profiles[i]),i);
    vector<Bits> sup(1<<m,0);
    for(int x=0;x<(1<<m);++x) for(int j=0;j<(int)ws.size();++j)
        if ((ws[j]&x)==x) sup[x] |= Bits(1)<<j;
    vector<Bits> winners(profiles.size(),0);
    for (int i=0;i<(int)profiles.size();++i) for(int j=0;j<(int)ws.size();++j) {
        bool valid=true;
        for (int c=0;c<m && valid;++c) {
            int count=0;
            for (int b:profiles[i]) count += ((b & (1<<c)) && !(b & ws[j]));
            if (k*count>=n) valid=false;
        }
        if (valid) winners[i] |= Bits(1)<<j;
    }
    auto intersection = [&](Bits a) {
        int x=(1<<m)-1;
        for(int j=0;j<(int)ws.size();++j) if (a & (Bits(1)<<j)) x &= ws[j];
        return x;
    };
    long long deletions=0;
    int passes=0;
    bool changed=true, empty=false;
    while(changed && !empty) {
        changed=false; ++passes;
        for (int i=0;i<(int)profiles.size() && !empty;++i) {
            const Profile& p=profiles[i];
            for(int j=0;j<n && !empty;++j) {
                if(j && p[j]==p[j-1]) continue;
                int old=p[j], available=((1<<m)-1)&~old;
                for(int y=available; y; y=(y-1)&available) {
                    if (__builtin_popcount((unsigned)y)>k) continue;
                    int inter=intersection(winners[i]);
                    if ((inter&y)!=y) continue;
                    Profile q=p; q[j]=old|y; sort(q.begin(),q.end());
                    int t=id.at(key(q)), x=y|(inter&old);
                    Bits now=winners[t]&sup[x];
                    if(now!=winners[t]) {
                        deletions+=__builtin_popcount(winners[t]^now);
                        winners[t]=now; changed=true;
                        if(!now) {empty=true; break;}
                    }
                }
            }
        }
        cerr << "domain="<<n<<'-'<<m<<'-'<<k<<" pass="<<passes<<" deletions="<<deletions<<" empty="<<empty<<'\n';
    }
    if(argc==5) {
        ofstream out(argv[4]);
        if(!out) return 3;
        for (int i=0;i<(int)profiles.size();++i) {
            out << key(profiles[i]);
            for(int j=0;j<(int)ws.size();++j) if(winners[i] & (Bits(1)<<j)) out << ' ' << ws[j];
            out << '\n';
        }
    }
    long long bad=0, events=0, lost=0;
    int bad_i=-1,bad_t=-1,bad_x=0,bad_w=0;
    int lost_i=-1,lost_t=-1,lost_x=0,lost_w=0;
    if(!empty) for (int i=0;i<(int)profiles.size();++i) {
        const Profile& p=profiles[i];
        for(int j=0;j<n;++j) {
            if(j && p[j]==p[j-1]) continue;
            int old=p[j], available=((1<<m)-1)&~old;
            for(int y=available;y;y=(y-1)&available) {
                if (__builtin_popcount((unsigned)y)>k) continue;
                Profile q=p; q[j]=old|y; sort(q.begin(),q.end());
                int t=id.at(key(q)); ++events;
                for(int z=0;z<(int)ws.size();++z) if(winners[i] & (Bits(1)<<z)) {
                    int w=ws[z];
                    if((w&y)!=y) continue;
                    int x=y|(w&old);
                    if (!(winners[t] & (Bits(1)<<z))) {
                        ++lost;
                        if(lost_i<0) { lost_i=i; lost_t=t; lost_x=x; lost_w=w; }
                    }
                    if(!(winners[t]&sup[x])) {
                        ++bad;
                        if(bad_i<0) { bad_i=i; bad_t=t; bad_x=x; bad_w=w; }
                    }
                }
            }
        }
    }
    cout << "{\"n\":"<<n<<",\"m\":"<<m<<",\"k\":"<<k<<",\"profiles\":"<<profiles.size()<<",\"passes\":"<<passes<<",\"deletions\":"<<deletions<<",\"empty\":"<<(empty?"true":"false")<<",\"events_checked\":"<<events<<",\"some_violations\":"<<bad<<",\"lost_witnesses\":"<<lost;
    auto printp=[](const Profile& p) { cout<<'['; for(int j=0;j<(int)p.size();++j) {if(j)cout<<',';cout<<(int)p[j];} cout<<']'; };
    if(bad_i>=0) {
        cout<<",\"source_profile\":";printp(profiles[bad_i]);
        cout<<",\"target_profile\":";printp(profiles[bad_t]);
        cout<<",\"x\":"<<bad_x<<",\"source_witness\":"<<bad_w;
    }
    if(lost_i>=0) {
        cout<<",\"lost_source_profile\":";printp(profiles[lost_i]);
        cout<<",\"lost_target_profile\":";printp(profiles[lost_t]);
        cout<<",\"lost_x\":"<<lost_x<<",\"lost_w\":"<<lost_w;
    }
    cout<<"}\n";
}
