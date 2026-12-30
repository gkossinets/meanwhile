"""Fetch Wikipedia "year" and "year in X" pages (batched, one request at a time, honours Retry-After)."""
import requests,json,time,os
S=requests.Session();S.headers['User-Agent']='MeanwhileBrowser/0.1 (prototype; https://github.com/gkossinets)'
F='cache/raw_wikipedia.json';D=json.load(open(F)) if os.path.exists(F) else {}
T=[]
for k in ('{} in music','{}','{} in science','{} in literature','{} in art','{} in architecture'):
  T+=[k.format(y) for y in range(1450,1901)]
T=[t for t in T if t not in D]
for a in range(0,len(T),50):
  b=T[a:a+50]
  for n in range(12):
    r=S.get('https://en.wikipedia.org/w/api.php',params=dict(action='query',prop='revisions',rvprop='content',rvslots='main',titles='|'.join(b),format='json',formatversion=2,redirects=1,maxlag=5),timeout=90)
    if r.status_code==200 and 'query' in r.text[:4000000]: break
    w=int(r.headers.get('Retry-After') or 30)+2;print('wait',w,r.status_code,flush=True);time.sleep(w)
  else: print('gave up');break
  j=r.json()['query'];red={x['to']:x['from'] for x in j.get('redirects',[])}
  for t in b:D.setdefault(t,'')
  for p in j['pages']:
    if 'revisions' in p:D[red.get(p['title'],p['title'])]=p['revisions'][0]['slots']['main']['content']
  json.dump(D,open(F,'w'));print(a+50,len(T),sum(1 for v in D.values() if v),flush=True);time.sleep(2)
