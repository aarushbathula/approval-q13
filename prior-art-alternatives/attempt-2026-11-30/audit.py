"""Certificate checker mutation tests, plus runtime and result accounting."""
import copy
import contextlib
import io
import json
from pathlib import Path
import platform
import tempfile
import scipy
from check_certificates import check

base = json.loads(Path('dominance_trap_13.json').read_text())
mutants = {}
z = copy.deepcopy(base); z['committees'].pop(); mutants['omitted_committee'] = z
z = copy.deepcopy(base); z['committees'][0]['x'][0] = '0'; mutants['zero_winner_price'] = z
z = copy.deepcopy(base); z['committees'][0]['dominators'] = []; mutants['omitted_dominator'] = z
z = copy.deepcopy(base)
for r in z['committees']:
    if r['kind'] == 'infeasible': r['y'] = ['0'] * len(r['y']); break
mutants['zero_farkas_vector'] = z
with tempfile.TemporaryDirectory() as tmp:
    for name, z in mutants.items():
        path = Path(tmp) / (name + '.json'); path.write_text(json.dumps(z))
        try:
            with contextlib.redirect_stdout(io.StringIO()): check(path)
        except AssertionError:
            print(json.dumps({'mutant': name, 'rejected': True}))
        else:
            raise AssertionError('mutant accepted: ' + name)

files = ['dominance_trap_13.json', 'bgp_example_D1.json', 'book_A9_control.json', 'cycle7_incumbent.json']
rows = [r for f in files for r in json.loads(Path(f).read_text())['committees']]
print(json.dumps({'python': platform.python_version(), 'scipy': scipy.__version__,
      'committees': len(rows), 'price_witnesses': sum(r['kind']=='price' for r in rows),
      'farkas_witnesses': sum(r['kind']=='infeasible' for r in rows),
      'pareto_optimal': sum(not r['dominators'] for r in rows),
      'jointly_acceptable': sum(not r['dominators'] and r['kind']=='price' for r in rows)}))
