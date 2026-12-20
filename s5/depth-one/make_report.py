#!/usr/bin/env python3
"""Generate REPORT.md and results.csv solely from saved machine-readable records."""
import csv, hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def main():
    plan=json.loads((ROOT/'plan.json').read_text())
    controls=json.loads((ROOT/'controls.json').read_text())
    records=[]
    for m,k,d in plan['domains']:
        path=ROOT/'raw'/f'm{m}-k{k}-{d}.json'
        row=json.loads(path.read_text()) if path.exists() else dict(m=m,k=k,definition=d,status='NOT RUN',n='unbounded',solver='Z3')
        assert (row['m'],row['k'],row['definition'])==(m,k,d)
        if row['status']=='UNSAT':
            assert row['C3']['status']=='UNSAT'
            assert (ROOT/row['smt2']).exists()
            assert hashlib.sha256((ROOT/row['smt2']).read_bytes()).hexdigest()==row['sha256']
            if row.get('label')!='single-solver (Z3)':
                assert row['cvc5_A']['status']=='UNSAT' and row['cvc5_B']['status']=='UNSAT'
            assert hashlib.sha256((ROOT/row['C3']['smt2']).read_bytes()).hexdigest()==row['C3']['sha256']
        records.append(row)
    by={(r['m'],r['k'],r['definition']):r for r in records}
    contradictions=[]
    for r in records:
        if r['status']=='SAT':
            for key,target in by.items():
                implied = target['k']==r['k'] and target['m']>=r['m'] and (r['definition']=='2019' or target['definition']=='book')
                if implied and target['status']=='UNSAT': contradictions.append([r,key])
    assert not contradictions, contradictions
    fields=['m','k','definition','n','status','solver','solver_version','label','commit','wall_seconds','peak_memory_bytes','smt2','reason']
    with (ROOT/'results.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fields,extrasaction='ignore'); w.writeheader(); w.writerows(records)
    checks=controls['checks']; passed=[c for c in checks if c['passed']]; failed=[c for c in checks if not c['passed']]
    assert len(passed)+len(failed)==len(checks)
    if controls['status']=='PASS':
        assert not failed and not controls['failures']
        for d in plan['definitions']: assert controls['C2']['nontrivial'][d]>=plan['C2_target']
    profile_path=ROOT/'control_profiles.jsonl'
    profiles=[json.loads(s) for s in profile_path.read_text().splitlines()] if profile_path.exists() else []
    for d in plan['definitions']:
        rows=[r for r in profiles if r['definition']==d]
        if rows and controls['status']=='PASS':
            assert len(rows)==controls['C2']['attempts'][d]
            assert sum(len(r['survivors'])<len(r['jr']) for r in rows)==controls['C2']['nontrivial'][d]
        assert all(r['jr']==r['brute_jr'] and r['survivors']==r['brute_survivors'] for r in rows) or controls['status']=='FAILED'
    sat=[r for r in records if r['status']=='SAT']
    unsat=[r for r in records if r['status']=='UNSAT']
    statuses={s:sum(r['status']==s for r in records) for s in sorted({r['status'] for r in records})}
    lines=['# Depth-one EVERY pilot', '','Session started '+plan['date']+'; report date '+plan.get('report_date',plan['date'])+'. Offline; no novelty claim. S2 remains DEAD. Nothing sent or published. STATUS.md unchanged by session instruction.','',
        '## Verdict','',
        'Status counts: '+', '.join(f'{s}: {n}' for s,n in statuses.items())+'.', '']
    if not sat:
        assert all(r['status']!='SAT' for r in records)
        lines+=['no depth-1 EVERY witness for the (m,k) marked UNSAT','',
                'This does not establish existence of a rule. Other verdicts are inconclusive. No depth-two search was run.']
    else: lines+=['SAT recorded. Search must stop for standalone verification; see witness records. This report does not claim Q13 is solved.']
    lines+=['','Every search row uses integer counts for every ballot subset, including the empty subset; electorate size is unbounded. Only JR is encoded.','',
        '| m | k | Definition | Verdict | Solver / validation | Wall seconds | Peak bytes |',
        '|---:|---:|---|---|---|---:|---:|']
    for r in records:
        lines.append(f"| {r['m']} | {r['k']} | {r['definition']} | {r['status']} | {r.get('label',r['solver'])} | {r.get('wall_seconds','—')} | {r.get('peak_memory_bytes','—')} |")
    lines+=['','## Controls','',f"Control verdict: {controls['status']}. Recorded checks passed: {len(passed)} of {len(checks)}. Failures: {len(failed)}.",
        '',f"Control code commit: `{controls['commit']}`. Source hashes are in controls.json.", '',
        '| Check | Domain | Definition | n | Engine | Actual | Expected | Verdict |','|---|---|---|---|---|---|---|---|']
    for c in checks:
        engine='cvc5' if 'cvc5' in c['name'] else ('Z3 + independent brute' if 'brute' in c['name'] or c['name'].startswith('C2') else 'Z3')
        lines.append(f"| {c['name']} | ({c['m']},{c['k']}) | {c['definition']} | {c['n']} | {engine} | {json.dumps(c['actual'])} | {json.dumps(c['expected'])} | {'PASS' if c['passed'] else 'FAILED'} |")
    replay=json.loads((ROOT/'control_replay.json').read_text()) if (ROOT/'control_replay.json').exists() else None
    if replay and controls['status']=='PASS':
        assert replay['identical'] and replay['initial_profiles_sha256']==replay['replay_profiles_sha256']
        assert hashlib.sha256((ROOT/'control_profiles.jsonl').read_bytes()).hexdigest()==replay['replay_profiles_sha256']
        lines+=['','The complete saved profile-comparison output is byte-for-byte identical between the initial and amended full control runs (control_replay.json).']
    lines+=['','Seeded comparisons validate implementation on the saved profiles; they are not evidence of absence of a witness. The independently written brute-force checker imports no encoding helpers.','',
              '| Definition | Profiles tested | Nontrivial (survivors fewer than JR) | Distinct ballot multisets | Distinct nontrivial multisets |','|---|---:|---:|---:|---:|']
    for d in plan['definitions']:
        rows=[r for r in profiles if r['definition']==d]
        lines.append(f"| {d} | {len(rows)} | {sum(len(r['survivors'])<len(r['jr']) for r in rows)} | {len({tuple(sorted(r['ballots'])) for r in rows})} | {len({tuple(sorted(r['ballots'])) for r in rows if len(r['survivors'])<len(r['jr'])})} |")
    lines+=['','Committee lists in the controls use bit masks: bit c denotes candidate c. C4 tests exclusion to emptiness with artificial inadmissibility. Each mutant uses the same Encoding class and flags. C3 uses unrestricted electorate size. All C3 results beside search queries are saved in the corresponding raw result.','',
        '## Proofs and provenance','',
        f"Proofs committed before controls at `{plan['proof_commit']}`. Current search implementation pin: `{plan.get('search_commit','NOT RUN')}`. The stored COMMIT.txt identifies the search implementation; raw results record it per query.",
        '', 'The written proofs cover the witness implication for labelled rules, count sufficiency, the exact encoding, the one-event obstruction, and the two SAT implications. No proof-assistant check is claimed. Full decided Encoding A formulas for UNSAT are under smt2/. A result receives a multi-solver label only if cvc5 also returns UNSAT on that export and on separately written direct encoding B. Each result records versions and metadata.','',
        'JR, PJR and EJR are distinct. The all-JR correspondence satisfies SOME under both definitions (local STATUS.md, S4.6p). Prior-art attributions, from that local record only: [Dong–J. Peters](https://arxiv.org/abs/2605.04612); [J. Peters](https://arxiv.org/abs/2410.10095); [Sánchez-Fernández–Fisteus](https://aamas.csc.liv.ac.uk/Proceedings/aamas2019/pdfs/p485.pdf), whose open question concerns PJR/EJR with strong SMWOPI and whose conclusion suggests SAT. No new literature search was made.','',
        '## Failures, reruns and changes','']
    code_commits=sorted({r['commit'] for r in records if 'commit' in r})
    lines+=['Search code commits represented in current result rows: '+', '.join('`'+c+'`' for c in code_commits)+'. Each row retains its own committed implementation identifier.','']
    history=json.loads((ROOT/'history.json').read_text())
    lines+=history['entries'] if history['entries'] else ['No failures, reruns, or code changes after observing results are recorded.']
    for r in records:
        if r.get('reason'): lines.append(f"- ({r['m']},{r['k']}), {r['definition']}, {r['solver']}, n unbounded: {r['status']}; {r['reason']}.")
    first=ROOT/'attempt1'
    if first.exists():
        prelim=[json.loads(p.read_text()) for p in (first/'raw').glob('*.json')]
        pc=json.loads((first/'controls.json').read_text())
        lines+=['', 'Preliminary control verdict: '+pc['status']+'. Preliminary query statuses: '+', '.join(f"{s}: {sum(r['status']==s for r in prelim)}" for s in sorted({r['status'] for r in prelim}))+'. Records retained in attempt1/.']
        lines+=['','Preliminary control code commit: `'+pc['commit']+'`. Preliminary search code commits: '+', '.join('`'+h+'`' for h in sorted({r['commit'] for r in prelim}))+'.']
        lines+=['','| Preliminary domain | Definition | n | Engine | Verdict | Diagnostic |','|---|---|---|---|---|---|']
        for r in sorted(prelim,key=lambda r:(r['m'],r['k'],r['definition'])):
            lines.append(f"| ({r['m']},{r['k']}) | {r['definition']} | {r['n']} | {r.get('label',r['solver'])} | {r['status']} | {r.get('reason','—')} |")
    incident_path=ROOT/'attempt2/incident.json'
    if incident_path.exists():
        incident=json.loads(incident_path.read_text())
        archived=json.loads((ROOT/'attempt2/raw/m7-k3-book.json').read_text())
        assert archived['status']=='UNSAT' and incident['peak_memory_bytes'] is None
        lines+=['','The interrupted attempt at ('+str(archived['m'])+','+str(archived['k'])+'), '+archived['definition']+', Z3, n unbounded saved UNSAT but did not meet the resource-recording protocol. Its estimated wall seconds were '+str(incident['wall_seconds_estimate'])+' ('+incident['wall_measurement']+'); peak memory was NOT RECORDED. cvc5 A was '+incident['cvc5_A']+'; cvc5 B was '+incident['cvc5_B']+'. This attempt is archived rather than treated as a clean completed run. Underlying cause: unknown.']
    guard_path=ROOT/'guard_controls.json'
    if guard_path.exists():
        gc=json.loads(guard_path.read_text())
        assert gc['status']=='PASS' and all(c['passed'] for c in gc['checks'])
        gp=json.loads((ROOT/'guard_control_provenance.json').read_text())
        for name,sha in gp['source_hashes'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==sha
        lines+=['','External resource-guard controls: '+gc['status']+'. Source commit: `'+gp['commit']+'` (provenance recorded after the run; sources unchanged).', '', '| Resource control | Expected | Actual | Wall seconds | Child peak bytes |','|---|---|---|---:|---:|']
        for c in gc['checks']:
            a=c['actual'];lines.append(f"| {c['name']} | {c['expected']} | {a['status']} | {a['wall_seconds']} | {a['peak_memory_bytes']} |")
    for r in records:
        if r.get('status')=='UNSAT' and r.get('finished') and r.get('label')=='single-solver (Z3)':
            lines.append(f"- Optional validation at ({r['m']},{r['k']}), {r['definition']}, n unbounded: cvc5 A {r.get('cvc5_A',{}).get('status','NOT FINISHED')}; cvc5 B {r.get('cvc5_B',{}).get('status','NOT RUN')}. The Z3 result alone supplies the stated UNSAT verdict.")
    lines+=['','## Costs and limits','',
        'Recorded query wall seconds: '+str(sum(r.get('wall_seconds',0) for r in records))+'. Control wall seconds: '+str(controls.get('wall_seconds','not recorded'))+'. Earlier attempt wall seconds charged to budget: '+str(plan.get('prior_wall_seconds',0))+'.',
        f"Query limit seconds: {plan['query_timeout_seconds']}; session search budget seconds: {plan['total_search_seconds']}; memory limit GB per query: {plan['mem_gb']}. Earlier completed rows record a single solver process's own peak. The repaired runner records each sequential solver child's own peak using wait4 and monitors live RSS from an external controller; the table reports the largest per-process peak, including the controller. This is not a measurement of summed process-group RAM. The earlier thread-guard attempt failed the nominal wall cap and lacked a peak record, as disclosed above. Control wall time is also charged against that cumulative budget. Only one query and one solver child run at a time; the supervising parent does not solve. Optional cvc5 calls on the repaired runner are capped at {plan.get('validation_timeout_seconds','not set')} seconds each, within the query cap. Idle time and unmetered planning/editing are excluded from the execution-time ledger. Token and dollar costs were not metered.",
        '', 'The depth-two proposal is in proof.md; it was not executed. Claims of universal absence are limited to the UNSAT domains in the table. No cause is inferred for an inconclusive result beyond the saved solver or watchdog reason.','',
        '## Reporting-rule audit','',
        '- R1 — MET: This entire report is generated by make_report.py from raw JSON and JSONL. Assertions validate verdict domains, control counts, comparison agreement, and SAT implication consistency.',
        '- R2 — MET: Controls run the same encoding code with flags; source hashes and commit identify it. Nontrivial comparison counts are tabulated. Mutants and artificial inadmissibility can fail.',
        '- R3 — MET: Causes are stated only as recorded diagnostic reasons; otherwise cause unknown.',
        '- R4 — MET: Process claims name commits above. No blinded or pre-registration claim is made.',
        '- R5 — MET: Each result names its candidate/committee domain, definition and solver; n is explicitly unbounded for search and fixed for profile controls.',
        '- R6 — MET: Solver and brute-force decisions use integers. Timings and memory telemetry do not affect mathematical feasibility. Seeded comparisons are implementation checks only.',
        '- R7 — MET: Failures, reruns, changes and inconclusive or unrun domains are listed explicitly. Resource-protocol compliance was NOT MET by the interrupted archived attempt; the revised guard has separate fault-injection controls.',
        '- R8 — MET: JR is kept separate from PJR/EJR; SOME and the requested local-source citations are stated above.']
    (ROOT/'REPORT.md').write_text('\n'.join(lines)+'\n')
    status=['# Proposed STATUS.md changes (not applied)', '',plan.get('report_date',plan['date'])+'. Session-specific S5 authorization only; S2 remains DEAD.', '',
        'Header: record an offline depth-one EVERY pilot for JR; do not call the result novel.',
        '', 'S5: pilot run with verdicts below. The session-only hold lift ends with this session. No email was sent.', '',
        'Claims: V only for written proofs and recorded decided domains. SAT and UNKNOWN require the qualifications in REPORT.md.', '',
        'Written proofs (V): witness soundness for labelled rules; count sufficiency; Encoding A equivalence; one-event non-obstruction; SAT implication from the paper definition to book; preservation on adding an unapproved candidate.', '']
    for r in records:
        label='V (solver decision in the stated scope)' if r['status']=='UNSAT' else 'N (no verified mathematical conclusion)'
        status.append(f"- {label}: ({r['m']},{r['k']}), {r['definition']}, n unbounded, {r.get('label',r['solver'])}: {r['status']}.")
    status+=['','Decision: no depth-two search, publication, or external communication; no implication from depth-one UNSAT to existence of a rule.',
        '', 'Costs: query wall seconds '+str(sum(r.get('wall_seconds',0) for r in records))+'; control wall seconds '+str(controls.get('wall_seconds','not recorded'))+'; earlier attempt wall seconds '+str(plan.get('prior_wall_seconds',0))+'. Token and dollar costs not metered.',
        '', 'Failures/reruns/changes: see REPORT.md and history.json. STATUS.md was left unchanged as explicitly requested.']
    (ROOT/'STATUS-changes.md').write_text('\n'.join(status)+'\n')

if __name__=='__main__':
    main()

