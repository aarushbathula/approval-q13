#include "../verify/common.hpp"

// Exhaust voter multisets. Candidate labels are retained. Every candidate must
// have at least one approver, as in the earlier exact finite-domain checks.
int main(int argc, char** argv) {
    if (argc != 4) throw runtime_error("usage: price_pilot n m k");
    const int n=stoi(argv[1]), m=stoi(argv[2]), k=stoi(argv[3]);
    if (n<1 || m<1 || m>8 || k<1 || k>m) throw runtime_error("unsupported dimensions");
    const auto ws=committees(m,k);
    vector<int> p(n);
    unsigned long long total=0, covered=0, po_count=0, lp_calls=0, feasible=0;
    unsigned long long min_priceable_po=ws.size();
    auto start=chrono::steady_clock::now();
    auto check=[&]() {
        ++total;
        int support=0; for(int a:p) support|=a;
        if(support!=(1<<m)-1) return;
        ++covered;
        unsigned long long compatible=0;
        for(int w:ws) {
            if(!pareto(p,w,ws)) continue;
            ++po_count; ++lp_calls;
            Price z;
            if(price(p,w,m,z)) {
                ++feasible; ++compatible;
            }
        }
        min_priceable_po=min(min_priceable_po, compatible);
        if(compatible==0) {
            cout << "COUNTEREXAMPLE n="<<n<<" m="<<m<<" k="<<k<<" p=";
            for(int a:p) cout<<a<<",";
            cout<<endl;
            exit(2);
        }
    };
    function<void(int,int)> gen=[&](int i,int lo) {
        if(i==n) {check(); return;}
        for(int a=lo;a<(1<<m);++a) {p[i]=a; gen(i+1,a);}
    };
    gen(0,0);
    cout << "{\"n\":"<<n<<",\"m\":"<<m<<",\"k\":"<<k
         <<",\"voter_multisets\":"<<total<<",\"covered\":"<<covered
         <<",\"po_committees\":"<<po_count<<",\"exact_lp_calls\":"<<lp_calls
         <<",\"feasible_po_committees\":"<<feasible
         <<",\"minimum_compatible_committees\":"<<min_priceable_po
         <<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()
         <<",\"counterexamples\":0}"<<endl;
}
