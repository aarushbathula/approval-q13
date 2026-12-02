# Builds variants of verify/fixpoint.cpp in the directory given as argv[1].
import sys,pathlib
out=pathlib.Path(sys.argv[1]);here=pathlib.Path(__file__).resolve().parent.parent/'verify'
s=(here/'fixpoint.cpp').read_text();(out/'common.hpp').write_text((here/'common.hpp').read_text())
(out/'fp.cpp').write_text(s)
A='if((r[j]&c)&&!(r[jj]&c))';B='if(!(r[j]&~c))'
assert s.count(A)==1 and s.count(B)==1
(out/'noSOME.cpp').write_text(s.replace(A,'if(false)'));(out/'noEVERY.cpp').write_text(s.replace(B,'if(false)'))
a=s.index('bool fastrep');b=s.index('int main')
# artificial "representation": EJR mode forces an impossible domain
m='bool fastrep(const vector<int>&p,int w,int m,int k,bool ejr){auto ws=committees(m,k);int t=0;for(int a:p)t+=pc(a);return w==ws[t%2]||(!ejr&&w==ws[2]);}\n'
(out/'artificial.cpp').write_text(s[:a]+m+s[b:])
