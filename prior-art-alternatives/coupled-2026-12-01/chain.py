"""Constructive disjoint-union theorem: exact price witnesses for every k.

The general argument is in REPORT.md. This script generates sanity checks of
the formulas; finite replay is not the proof of the theorem.
"""
from fractions import Fraction as Q
import json
from pathlib import Path

LOCAL=[5,13,9,6,10]
CHAIN=[0,8,9,11,15]  # empty, d, ad, abd, abcd


def thresholds(s,t):return [Q(2*t+3*s),Q(2*t+5*s,3),Q(t+3*s,2),Q(3*s,4)]


def interpolate(a,b,alpha):
    return [[(1-alpha)*x+alpha*y for x,y in zip(ar,br)] for ar,br in zip(a,b)]


def local(s,t,j,p):
    h0,h1,h2,h3=thresholds(s,t)
    z=[[Q(0)]*4 for _ in range(5)]
    if j==0:return z
    if j==1:
        low=[[Q(0)]*4 for _ in range(5)]
        low[1][3]=Q(s,3);low[2][3]=Q(t,3);low[4][3]=Q(t+4*s,3)
        high=[[Q(0)]*4 for _ in range(5)]
        for i,n in [(1,s),(2,t),(4,t+2*s)]:high[i][3]=Q(n)
        return interpolate(low,high,(p-h1)/(h0-h1))
    if j==2:
        for i,n in [(0,s),(1,s),(2,t)]:z[i][0]=Q(n)*p/(t+2*s)
        z[4][3]=p
        return z
    low=[[Q(0)]*4 for _ in range(5)]
    low[0][0]=h3;low[1][3]=h3;low[3][1]=h3
    if j==3:
        high=[[Q(0)]*4 for _ in range(5)]
        high[0][0]=Q(s);high[1][3]=Q(s);high[3][1]=Q(s)
        high[2][0]=Q(2*t+2*s,3);high[2][3]=Q(t-2*s,3)
        high[4][1]=Q(2*t+2*s,3);high[4][3]=Q(t+4*s,3)
        return interpolate(low,high,(p-h3)/(h1-h3))
    assert j==4
    for i in [0,1,3]:low[i][2]=Q(s,4)
    return [[x*p/h3 for x in row] for row in low]


def construct(blocks,k):
    assert all(s>0 and t>=4*s for s,t in blocks)
    events=sorted([(h,i) for i,(s,t) in enumerate(blocks) for h in thresholds(s,t)],reverse=True)
    state=[0]*len(blocks)
    for h,i in events[:k]:state[i]+=1
    p=events[k-1][0] if k else events[0][0]
    m=4*len(blocks);ts=[];counts=[];payments=[];w=0
    for b,((s,t),j) in enumerate(zip(blocks,state)):
        w |= CHAIN[j] << (4*b)
        for a,n,row in zip(LOCAL,[s,s,t,s,t+2*s],local(s,t,j,p)):
            ts.append(a << (4*b));counts.append(n)
            payments.append(['0']*(4*b)+list(map(str,row))+['0']*(m-4*b-4))
    return {'blocks':blocks,'k':k,'m':m,'types':ts,'counts':counts,'w':w,'p':str(p),
            'state':state,'payments':payments}


if __name__=='__main__':
    profiles=[[(1,4),(1,4)],[(1,4),(2,8)],[(32,128),(1,16)],[(2,9),(3,13)]]
    out=[construct(blocks,k) for blocks in profiles for k in range(9)]
    Path('chain-witnesses.json').write_text(json.dumps(out,indent=2))
    print(json.dumps({'constructions':len(out),'profiles':len(profiles),'m':8,'k':'0..8'}))
