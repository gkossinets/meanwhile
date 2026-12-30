"""Hover text. Usage: about.py [how many article introductions to fetch].
descriptions.json: one-line Wikidata descriptions for every main article.
site/data/about.json: two-sentence Wikipedia introductions for the most prominent ones."""
import json,glob,os,re,sys,time,requests
from wd import q
R=json.load(open('cache/links.json'));RD=json.load(open('cache/redirects.json'))
rows=[r for f in glob.glob('site/data/1*.json') for r in json.load(open(f))]
lives=json.load(open('site/data/lives.json'))
top={}
for r in rows:
  if r[7] in('x','h','m'): top[r[4]]=max(top.get(r[4],0),r[2]+(40 if r[7]=='x' else 0))
for l in lives: top[l[4]]=max(top.get(l[4],0),l[3]/3)
F='cache/descriptions.json';D=json.load(open(F)) if os.path.exists(F) else {}
need={}
for t in {r[4] for r in rows}|{l[4] for l in lives}:
  v=R.get(t) or R.get(RD.get(t,''))
  if v and t not in D: need.setdefault(v[0],[]).append(t)
ids=list(need)
for a in range(0,len(ids),400):
  for x in q('SELECT ?i ?d WHERE{VALUES ?i{%s} ?i schema:description ?d. FILTER(LANG(?d)="en")}'%' '.join('wd:'+i for i in ids[a:a+400])) or []:
    for t in need[x['i'].rsplit('/',1)[1]]: D[t]=x['d']
json.dump(D,open(F,'w'),ensure_ascii=False);print('descriptions',len(D),flush=True)
F='site/data/about.json';A=json.load(open(F)) if os.path.exists(F) else {}
S=requests.Session();S.headers['User-Agent']='MeanwhileBrowser/0.1 (prototype; https://github.com/gkossinets)'
T=[t for t in sorted(top,key=lambda t:-top[t]) if t not in A][:int(sys.argv[1]) if len(sys.argv)>1 else 0]
for a in range(0,len(T),20):
  for n in range(12):
    r=S.get('https://en.wikipedia.org/w/api.php',params=dict(action='query',prop='extracts',exintro=1,explaintext=1,exsentences=2,exlimit=20,titles='|'.join(T[a:a+20]),redirects=1,format='json',formatversion=2,maxlag=5),timeout=60)
    if r.status_code==200:break
    time.sleep(int(r.headers.get('Retry-After') or 30)+2)
  else:break
  j=r.json().get('query',{});back={}
  for x in j.get('normalized',[])+j.get('redirects',[]):back.setdefault(x['to'],[]).append(x['from'])
  for p in j.get('pages',[]):
    e=re.sub(r'\s*\((?:[^()]|\([^()]*\))*\)','',re.sub(r'\s+',' ',p.get('extract',''))).strip()
    if len(e)<30:continue
    if len(e)>300:e=e[:300].rsplit(' ',1)[0]+'…'
    names={p['title']}
    for _ in range(2):
      for m in list(names):names|=set(back.get(m,[]))
    for m in names&set(top):A[m]=e
  open(F,'w').write('{\n'+',\n'.join(json.dumps(k,ensure_ascii=False)+':'+json.dumps(v,ensure_ascii=False) for k,v in A.items())+'\n}')
  print(a,len(T),len(A),flush=True);time.sleep(2)
print('DONE',flush=True)
