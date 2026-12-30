"""Look up each linked article on Wikidata: sitelinks, types, countries, own dates."""
import json,os,time,urllib.parse
from wd import q
E=json.load(open('cache/entries.json'));F='cache/links.json';R=json.load(open(F)) if os.path.exists(F) else {}
RD=list(json.load(open('cache/redirects.json')).values()) if os.path.exists('cache/redirects.json') else []
T=[t for t in dict.fromkeys(RD) if not R.get(t)]+[t for t in dict.fromkeys(x for e in E for x in e['l'][:5]) if not RD and not R.get(t)]
def enc(t):return 'https://en.wikipedia.org/wiki/'+urllib.parse.quote(t.replace(' ','_'),safe="/:,()!*@;$~-_.")
N=300
for a in range(0,len(T),N):
  b=T[a:a+N];U={enc(t):t for t in b}
  r=q('''SELECT ?a ?i ?s (GROUP_CONCAT(DISTINCT ?c;separator=" ") AS ?cs) (GROUP_CONCAT(DISTINCT ?k;separator=" ") AS ?ks) (GROUP_CONCAT(DISTINCT ?y;separator=" ") AS ?ys) WHERE{
VALUES ?a{%s} ?a schema:about ?i. ?i wikibase:sitelinks ?s.
OPTIONAL{?i wdt:P31 ?c0. BIND(STRAFTER(STR(?c0),"entity/") AS ?c)}
OPTIONAL{?i wdt:P17|wdt:P495|wdt:P27 ?k0. BIND(STRAFTER(STR(?k0),"entity/") AS ?k)}
OPTIONAL{?i wdt:P585|wdt:P571|wdt:P577|wdt:P1191|wdt:P575|wdt:P580|wdt:P1619 ?y0. BIND(YEAR(?y0) AS ?y)}
} GROUP BY ?a ?i ?s'''%' '.join('<%s>'%u for u in U))
  if r is None: print('FAIL',a,flush=True);continue
  for t in b:R.setdefault(t,None)
  for x in r:
    t=U.get(x['a'])
    if t:R[t]=[x['i'].rsplit('/',1)[1],int(x['s']),x.get('cs','').split(),x.get('ks','').split(),[int(y) for y in x.get('ys','').split() if y.lstrip('-').isdigit()]]
  if a//N%10==0: json.dump(R,open(F,'w'));print(a,len(T),'hit',sum(1 for v in R.values() if v),'/',len(R),flush=True)
json.dump(R,open(F,'w'));print('DONE',len(R),sum(1 for v in R.values() if v),flush=True)
