#!/usr/bin/env python3
"""Met à jour data/publications.json depuis OpenAlex (identifiants 'openalex' dans data/members.json).
Usage : python3 tools/fetch_publications.py && python3 build.py"""
import json,urllib.request,urllib.parse,re,sys,time
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M={m['slug']:m['openalex'] for m in json.load(open(os.path.join(ROOT,'data','members.json'),encoding='utf-8'))}
def get(u):
    for i in range(4):
        try: return json.load(urllib.request.urlopen(u,timeout=60))
        except Exception as e: print("retry",e,file=sys.stderr); time.sleep(3)
def norm(t): return re.sub(r'[^a-z0-9]','',(t or '').lower())
out={}
for slug,ids in M.items():
    works=[];cursor='*'
    while cursor:
        u="https://api.openalex.org/works?per_page=200&cursor="+cursor+"&filter=author.id:"+"|".join(ids)
        d=get(u); works+=d['results']; cursor=d['meta'].get('next_cursor')
    seen={};pubs=[]
    for w in works:
        if not w.get('title'): continue
        k=norm(w['title'])
        if k in seen or len(k)<8: continue
        if w.get('type') in ('paratext','erratum','retraction','peer-review'): continue
        seen[k]=1
        src=((w.get('primary_location') or {}).get('source') or {})
        b=w.get('biblio') or {}
        pubs.append(dict(title=re.sub(r'<[^>]+>','',w['title']).strip(),year=w.get('publication_year'),
          authors=[a['author']['display_name'] for a in w.get('authorships',[])],
          venue=src.get('display_name'),type=w.get('type'),doi=w.get('doi'),
          url=(w.get('primary_location') or {}).get('landing_page_url'),
          cited=w.get('cited_by_count',0),vol=b.get('volume'),issue=b.get('issue'),
          pages=(b.get('first_page') or '')+('-'+b['last_page'] if b.get('last_page') and b.get('last_page')!=b.get('first_page') else ''),
          oa=w['id'].split('/')[-1]))
    pubs.sort(key=lambda p:(-(p['year'] or 0),p['title']))
    # profile stats/topics
    topics={}
    for i in ids:
        a=get("https://api.openalex.org/authors/"+i)
        for t in a.get('topics',[])[:12]: topics[t['display_name']]=topics.get(t['display_name'],0)+t['count']
        orcid=a.get('orcid') or out.get(slug,{}).get('orcid')
    out[slug]=dict(openalex=ids,orcid=orcid,topics=sorted(topics,key=lambda k:-topics[k])[:8],pubs=pubs,
       cited=sum(p['cited'] for p in pubs))
    print(slug,len(works),len(pubs),out[slug]['cited'],out[slug]['topics'][:3],file=sys.stderr)
json.dump(out,open(os.path.join(ROOT,'data','publications.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
