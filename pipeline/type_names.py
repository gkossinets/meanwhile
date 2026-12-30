"""Names of the Wikidata types met in links.json; build.py uses them to recognise places and abstract topics."""
import json
from wd import q
R=json.load(open('cache/links.json'));T=sorted({t for v in R.values() if v for t in v[2]});L={}
for a in range(0,len(T),400):
  for x in q('SELECT ?i ?l WHERE{VALUES ?i{%s} ?i rdfs:label ?l. FILTER(LANG(?l) IN("en","mul"))}'%' '.join('wd:'+k for k in T[a:a+400])) or []:L[x['i'].rsplit('/',1)[1]]=x['l']
json.dump(L,open('cache/types.json','w'));print(len(T),len(L))
