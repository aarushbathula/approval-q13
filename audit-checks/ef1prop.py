# does EF1 (after shifting agent's min to 0) imply PROPf1 for cell (n,k)? exact LP per position pattern
import itertools,numpy as np
from scipy.optimize import linprog
def cell(n,k):
    # vars: x[0..k-1] own ascending, y[j][0..k-1] ascending; maximise T-(u-x0+b) and normalise; b=max y
    N=n*k; own=list(range(k)); Y=[list(range(k*(j),k*(j+1))) for j in range(1,n)]
    best=-1
    for zero in (0,1):  # item with value 0 in own bundle or in bundle 1
        A=[];b=[]
        def le(co,rhs=0):
            r=np.zeros(N+1); 
            for i,c in co: r[i]+=c
            A.append(r); b.append(rhs)
        for B in [own]+Y:
            for p,q in zip(B,B[1:]): le([(p,1),(q,-1)])
        for B in Y:
            le([(p,1) for p in B[:-1]]+[(p,-1) for p in own])      # EF1
            le([(B[-1],1),(N,-1)])                                  # b>=max
        for i in own: le([(i,1),(N,-1)]) if False else None
        z= own[0] if zero==0 else Y[0][0]
        # own items may exceed b; scale so every value <=1
        c=np.zeros(N+1)
        for i in range(N): c[i]-=1/n
        for i in own: c[i]+=1
        c[own[0]]-=1; c[N]+=1
        bounds=[(0,1)]*(N+1); bounds[z]=(0,0)
        # exact b=max y: b free above max only helps own agent, so minimisation picks b=max
        r=linprog(c,A_ub=np.array(A),b_ub=b,bounds=bounds,method='highs')
        best=max(best,-r.fun)
    return best
for n in range(2,6):
    print('n',n,[(k,round(cell(n,k),4)) for k in range(2,8)],'(0 => EF1+shift implies PROPf1)')
