import ast,json,math,itertools,collections,hashlib
from pathlib import Path
r=Path(__file__).resolve().parent
# Count orbit weights independently for the two exhaustive parameterisations.
def weight(xs):
 z=math.factorial(len(xs))
 for c in collections.Counter(xs).values():z//=math.factorial(c)
 return z
voter_total=sum(weight(json.loads(line)['p']) for line in (r/'C-exhaust-certificates.jsonl').open())
col_total=sum(weight(cols) for cols in itertools.combinations_with_replacement(range(1,16),5))
assert voter_total==col_total==15**5
# Compare every original printed LP cell with the exact fraction, at its printed precision.
original={}
for line in (r/'original-ef1prop.py.txt').read_text().splitlines():
 n=int(line.split()[1]);cells=ast.literal_eval(line[line.index('['):line.index(']')+1])
 for k,v in cells: original[n,k]=v
from fractions import Fraction as F
for z in json.loads((r/'D.json').read_text()):
 assert abs(F(str(original[z['n'],z['k']]))-F(z['largest_positive_shortfall']))<=F(1,20000)
sources={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (r.parent/'audit-checks').iterdir() if p.name in ['sm.cpp','sm2.cpp','price.py','ef1prop.py','hand6.py']}
(r/'phase2-audit.json').write_text(json.dumps({'ordered_exhaustive_price_profiles':voter_total,'candidate_column_orbit_weight':col_total,'D_printed_cells_match':24,'original_source_sha256':sources},indent=2)+'\n')
