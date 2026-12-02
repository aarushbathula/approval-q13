from itertools import combinations
def jr(P,W,k):
    n=len(P)
    return all(sum(1 for b in P if c in b and not(set(b)&set(W)))*k<n for c in 'xcyuvw' if c not in W)
A=[{'x'},{'x'},{'c'},{'c'},{'y'},{'u','y'},{'v','y'},{'w','y'}]
J=[W for W in combinations('xcyuvw',4) if jr(A,W,4)]
print('JR committees at A',J,'forced',set.intersection(*map(set,J)))
B=[set(b) for b in A]; B[2]|={'x','y'}
print('xuvw JR after voter 3 adds x,y:',jr(B,('x','u','v','w'),4),' (lacks y => all-JR rule violates support monotonicity)')
