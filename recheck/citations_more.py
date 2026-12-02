import json,urllib.request,time
def get(u):
    for t in range(6):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'python-urllib'}),timeout=25))
        except Exception as e: err=e; time.sleep(12)
    print('FAIL',err)
for q in ['ARXIV:2007.01795','ARXIV:2410.10095']:
    off=0;n=0
    while True:
        d=get(f'https://api.semanticscholar.org/graph/v1/paper/{q}/citations?fields=title,year,externalIds&limit=500&offset={off}')
        if not d: break
        for x in d['data']:
            p=x['citingPaper'];n+=1;t=(p.get('title') or '')
            if q.endswith('10095') or any(w in t.lower() for w in('monoton','resolut','support','impossib')): print(q,p.get('year'),(p.get('externalIds')or{}).get('ArXiv'),t)
        if 'next' not in d: break
        off=d['next']
    print(q,n)
d=get('https://api.openalex.org/works?filter=cites:W4413076676&per-page=50&select=title,publication_date,doi')
for r in d['results']: print('OA cites Peters',r['publication_date'],r['title'],r['doi'])
