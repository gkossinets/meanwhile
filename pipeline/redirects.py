"""Resolve link titles Wikidata did not know (mostly redirects) through Wikipedia, most frequent first."""
import json,requests,time,sys
from collections import Counter
E=json.load(open('cache/entries.json'));R=json.load(open('cache/links.json'))
c=Counter(x for e in E for x in e['l'][:3] if not R.get(x));T=[t for t,n in c.most_common() if n>=2][:int(sys.argv[1])]
print(len(c),'missing;',len(T),'to resolve',flush=True)
S=requests.Session();S.headers['User-Agent']='MeanwhileBrowser/0.1 (prototype; https://github.com/gkossinets)';M={}
for a in range(0,len(T),50):
  for n in range(12):
    r=S.get('https://en.wikipedia.org/w/api.php',params=dict(action='query',titles='|'.join(T[a:a+50]),redirects=1,format='json',formatversion=2,maxlag=5),timeout=60)
    if r.status_code==200:break
    time.sleep(int(r.headers.get('Retry-After') or 30)+2)
  else:break
  j=r.json().get('query',{});nm={x['to']:x['from'] for x in j.get('normalized',[])}
  for x in j.get('redirects',[]):M[nm.get(x['from'],x['from'])]=x['to']
  json.dump(M,open('cache/redirects.json','w'));print(a,len(M),flush=True);time.sleep(2)
print('DONE',flush=True)
