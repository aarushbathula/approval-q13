import json,urllib.request,urllib.parse,time
def get(u):
    for t in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'python-urllib'}),timeout=25))
        except Exception as e: err=e; time.sleep(4)
    raise SystemExit(f'request failed 3 times, no citation counts written: {u[:110]} {err}')
def oa(title):
    d=get('https://api.openalex.org/works?per-page=5&search='+urllib.parse.quote(title)+'&select=id,doi,title,publication_year,cited_by_count')
    for r in (d or {}).get('results',[]): print('  cand',r['id'],r['publication_year'],r['cited_by_count'],r['doi'],r['title'][:90])
    return (d or {}).get('results',[])
seen={}
for t in ['Monotonicity axioms in approval-based multi-winner voting rules','Multi-Winner Voting with Approval Preferences Lackner Skowron','Robust Committee Voting, or The Other Side of Representation','Candidate Resignation Monotonicity in Approval-Based Committee Elections']:
    print('##',t)
    for r in oa(t)[:5]:
        if not any(w in r['title'].lower() for w in('monotonicity axioms','approval preferences','other side of rep','resignation')): continue
        c=1
        while True:
            d=get(f"https://api.openalex.org/works?filter=cites:{r['id'].split('/')[-1]}&per-page=100&page={c}&select=id,title,publication_year,publication_date")
            if not d: break
            for x in d['results']: seen.setdefault((x['title'] or '')[:130],(x['publication_date'],t[:20]))
            if c*100>=d['meta']['count']: break
            c+=1
print('OPENALEX citers',len(seen))
S2={}
for pid in ['ARXIV:1710.04246','ARXIV:2007.01795','ARXIV:2506.18643','ARXIV:2608.06156']:
    off=0;n=0
    while True:
        d=get(f'https://api.semanticscholar.org/graph/v1/paper/{pid}/citations?fields=title,year,externalIds&limit=500&offset={off}')
        if not d: break
        for x in d['data']:
            p=x['citingPaper'];S2.setdefault((p.get('title') or '')[:130],(p.get('year'),(p.get('externalIds') or {}).get('ArXiv'),pid));n+=1
        if 'next' not in d: break
        off=d['next'];time.sleep(3)
    print('S2',pid,n);time.sleep(4)
json.dump({'oa':{k:v for k,v in seen.items()},'s2':S2},open('cites.json','w'))
kw=('monoton','proportional','justified','approval','committee','multiwinner','multi-winner','sat','impossib','pav','phragm')
al={}
for k,v in list(seen.items())+list(S2.items()): al.setdefault(k.lower(),(k,v))
for k,(o,v) in sorted(al.items(),key=lambda z:str(z[1][1][0])):
    if any(w in k for w in('monoton','impossib','sat ','automated','axiom','strategyproof','justified')): print(v[0],v[1],o)
