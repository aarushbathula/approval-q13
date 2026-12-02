from fractions import Fraction as F
from bd import check
from pathlib import Path
out=[]
def catch(name,actual,mutant):
 assert actual is False and mutant is True,name
 out.append(name+': handmade violation rejected; deliberately broken implementation accepted and caught')
# Mutant EF1 subtracts twice the outside maximum.
efbad=[[F(0),F(0)],[F(1),F(1)]]
mutant_ef=lambda bundles: all(sum(bundles[0])>=sum(b)-2*max(b) for b in bundles[1:])
catch('EF1',check(efbad)[0],mutant_ef(efbad))
# Mutant PROPf1 forgets to remove the owned item.
b=[[F(3,5)]*5, [F(0)]+[F(1)]*4]
catch('PROPf1',check(b)[1],sum(b[0])+max(b[1])>=sum(map(sum,b))/2)
# Mutant optimizer asserts zero on every domain; checked against direct witness.
short=check(b)[2]
mutant_bound=lambda n,k: F(0)
catch('D claimed zero bound',short<=0,mutant_bound(2,5)==0)
Path(__file__).with_name('nonvacuity-python.txt').write_text('\n'.join(out)+'\n')
print('\n'.join(out))
