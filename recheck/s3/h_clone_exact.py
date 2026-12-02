from fractions import Fraction as F
import itertools,json,csv
X=[[0,1,0,1,1],[0,0,1,1,1],[1,0,0,1,1]];m=5;n=3
def H(ax,X=X):
    n=len(X);p=[F(sum(r[c] for r in X),n) for c in range(len(ax))];o=e=0
    for h,l,k in itertools.combinations(ax,3):
        o+=sum(r[h]*(1-r[l])*r[k] for r in X); e+=n*p[h]*(1-p[l])*p[k]
    return (F(o)/e if e else F(0)),o,e
axs=[a for a in itertools.permutations(range(m)) if a[0]<a[-1]]
v={a:H(a) for a in axs};mn=min(x[0] for x in v.values())
opt=[a for a in axs if v[a][0]==mn];print('min',mn,'optimal',len(opt));
for a in opt: print(a,v[a])
def bad(a,X):
    for c,d in itertools.combinations(range(len(a)),2):
        if all(r[c]==r[d] for r in X) and any(r[c] for r in X):
            i,j=sorted((a.index(c),a.index(d)))
            if any(any(r[c] and not r[x] for r in X) for x in a[i+1:j]): return True
    return False
print('violating optimal axes',[a for a in opt if bad(a,X)])
# exact: smallest n at m=5 with clone pair, H violation, all cloned profiles n<=3
for nn in (1,2,3):
    cnt=tot=0
    for ids in itertools.combinations_with_replacement(range(1,16),nn):
        P=[[b>>j&1 for j in range(4)] for b in ids]
        for a in range(4):
            Y=[r+[r[a]] for r in P]
            if not any(r[a] for r in Y): continue
            tot+=1;vv={x:H(x,Y)[0] for x in axs};mm=min(vv.values())
            cnt+=any(vv[x]==mm and bad(x,Y) for x in axs)
    print('n',nn,'profiles',tot,'H violations (exact)',cnt,flush=True)
D=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','..','s3','')
me=list(csv.DictReader(open(D+'means.csv')));pa=list(csv.DictReader(open(D+'paired.csv')));R=['VD','MF','BC','MS','FT','H']
for mod in('M1','M2','M3'):
    for an in('CA','PCAcor'):
        q=[r for r in pa if r['model']==mod and r['contrast'].startswith(an+' minus') and r['contrast'].split()[-1] in R]
        print(mod,an,'wins',sum(float(r['mean'])<0 and float(r['holm_p'])<.05 for r in q),'losses',sum(float(r['mean'])>0 and float(r['holm_p'])<.05 for r in q),len(q))
m1=[r for r in me if r['model']=='M1']
print('CA<H',sum(float(r['CA_all'])<float(r['H_all']) for r in m1),'CA<FT',sum(float(r['CA_all'])<float(r['FT_all']) for r in m1),'PCAcor<CA',sum(float(r['PCAcor_all'])<float(r['CA_all']) for r in m1))
for an,o in(('CA','H'),('CA','FT'),('CA','PCAcor')):
    q=[r for r in pa if r['model']=='M1' and r['contrast']==f'{an} minus {o}'];print(an,o,'sig wins',sum(float(r['mean'])<0 and float(r['holm_p'])<.05 for r in q),'sig losses',sum(float(r['mean'])>0 and float(r['holm_p'])<.05 for r in q))
for r in me:
    if r['model']=='M2': print(r['setting'],{k:round(float(r[k+'_all']),2) for k in R+['CA','PCAcor']})
