"""Rank entries, tag regions, attach lifespans, write site/data/*.json."""
import json,re,math,os
from collections import Counter,defaultdict
from wd import q
E=json.load(open('cache/entries.json'));R=json.load(open('cache/links.json'));Y0,Y1=1450,1900
DESC=json.load(open('cache/descriptions.json')) if os.path.exists('cache/descriptions.json') else {}
if os.path.exists('cache/redirects.json'):
  for a,b in json.load(open('cache/redirects.json')).items():
    if not R.get(a) and R.get(b): R[a]=R[b]
# Entries dropped because the source is mistaken: (year, words in the entry).
WRONG=[(1660,'a 36-year-old member of the Parliament')]   # Pepys was 26, and not yet in Parliament
TL=json.load(open('cache/types.json'))
GEO=re.compile(r'island|archipelago|\bcity|state\b|country|province|territor|county|region|river|mountain|municipal|capital|colony|continent|settlement|town|village|district|department|sea\b|ocean|desert|peninsula|empire|kingdom|republic|religio|concept|discipline|field of|branch of|language|ethnic|occupation|profession|genre|type of|class of|phenomen|number|metal|currency|plant|animal|food|material|substance|constant',re.I)
# Things that happen are not places, whatever words their type contains: a "city fire" is a fire.
HAPPENS=re.compile(r'\b(fire|battle|siege|war|warfare|revolt|rebellion|uprising|revolution|earthquake|eruption|flood|storm|disaster|famine|epidemic|outbreak|massacre|riot|treaty|coup|assassination|expedition|campaign|conquest|coronation|funeral|election|trial|event|crisis|accident)\b',re.I)
geo=lambda v:any(GEO.search(TL.get(t,'')) and not HAPPENS.search(TL.get(t,'')) and t not in ('Q7725634','Q11344') for t in v[2])
def qs(s):return set(s.split())
# --- country QID -> region code
G={'gb':'Q145 Q174193 Q161885 Q179876 Q21 Q230791 Q22 Q330362 Q8680 Q25 Q25230 Q785 Q9676','ie':'Q27 Q215530',
'fr':'Q142 Q70972 Q58296 Q71084 Q71092','de':'Q183 Q12548 Q131964 Q27306 Q40 Q153015 Q696651 Q28513 Q533534 Q701614 Q157367 Q699964 Q156199 Q7904317 Q153136 Q1055 Q154195 Q43287 Q1206012 Q164079 Q3462133 Q2227570 Q159631 Q186320 Q38872 Q155570 Q326029 Q347',
'mt':'Q233','it':'Q38 Q4948 Q170174 Q172579 Q173065 Q148540 Q154849 Q174306 Q153529 Q2252973 Q1235720 Q223936 Q237 Q188586 Q165154','es':'Q29 Q45670 Q217196 Q45 Q80702 Q3399982 Q204920 Q199442 Q179293',
'nl':'Q170072 Q31 Q55 Q29999 Q1031430 Q622783 Q6581823 Q32','no':'Q34 Q756617 Q20 Q35 Q33 Q189 Q62651 Q62623','ch':'Q39 Q23366230 Q435583',
'ee':'Q28 Q36 Q172107 Q218 Q42585 Q213 Q41 Q171150 Q212 Q191 Q224 Q10957559 Q403 Q221457 Q219 Q215 Q49683 Q214 Q655621 Q1649871 Q222 Q37 Q389004 Q211 Q184 Q217 Q225 Q221 Q236',
'ru':'Q34266 Q159 Q186096 Q15180 Q170770','us':'Q30 Q81931','ca':'Q16',
'la':'Q96 Q155 Q298 Q414 Q419 Q170603 Q717 Q241 Q77 Q736 Q739 Q790 Q750 Q242 Q733 Q766 Q774 Q244 Q786',
'me':'Q12560 Q43 Q79 Q801 Q1028 Q794 Q822 Q18234383 Q878 Q842 Q398 Q948 Q262 Q858 Q230','in':'Q668 Q843 Q129286 Q112660052 Q854 Q33296',
'cn':'Q148 Q8733 Q9903 Q865','jp':'Q17 Q205662 Q188712','as':'Q928 Q252 Q836 Q28179 Q881 Q833 Q869 Q424 Q334 Q884',
'af':'Q258 Q115 Q1049 Q1033 Q117 Q1019 Q1027 Q1014 Q986 Q114 Q1009 Q1037 Q1042 Q924 Q1005 Q1044 Q1036','oc':'Q408 Q664 Q691 Q686 Q683'}
CO={k:g for g,s in G.items() for k in s.split()}
rest=sorted({k for v in R.values() if v for k in v[3]}-set(CO))
if os.path.exists('cache/continents.json'):C=json.load(open('cache/continents.json'))
else:
  C={}
  for a in range(0,len(rest),200):
    for x in q('SELECT ?i ?c WHERE{VALUES ?i{%s} ?i wdt:P30 ?c}'%' '.join('wd:'+k for k in rest[a:a+200])) or []: C.setdefault(x['i'].rsplit('/',1)[1],x['c'].rsplit('/',1)[1])
  json.dump(C,open('cache/continents.json','w'))
CONT={'Q49':'la','Q18':'la','Q15':'af','Q48':'as','Q538':'oc','Q55643':'oc','Q3960':'oc'}  # unknown European states stay untagged
for k,c in C.items():
  if c in CONT: CO.setdefault(k,CONT[c])
# --- link classes
PLACE=qs('Q35657 Q13212489 Q1221156 Q10864048 Q5852411 Q1549591 Q515 Q47461344x Q3024240 Q3957 Q1093829 Q23442 Q6256 Q3624078 Q4022 Q484170 Q486972 Q1115575 Q747074 Q42744322 Q532 Q82794 Q2264924 Q15127012 Q51929311 Q18511725 Q7897276 Q2074737 Q62049 Q8502 Q1187811 Q902814 Q19953632 Q133156 Q61002702 Q5107 Q1520223 Q207272')
VAGUE=qs('Q9174 Q31629 Q212434 Q170544 Q1792644 Q9134 Q4164871 Q41710 Q13406463 Q16521 Q11862829 Q113145171 Q355567 Q28640 Q12737077 Q1620908 Q17524420 Q45400320 Q1288568 Q11514315 Q33742 Q34770 Q223393 Q188451 Q164950 Q18340514 Q112193867 Q12136 Q43229')
HUM='Q5'
def kind(v):
  t=set(v[2])
  if HUM in t:return 'h'
  if t&PLACE:return 'p'
  if t&VAGUE or geo(v):return 'p' if geo(v) and v[3] else 'v'
  return 'x'
LIFE=json.load(open('cache/lives.json')) if os.path.exists('cache/lives.json') else {}
def score(e):
  best=(0,None,'')
  for n,x in enumerate(e['l'][:5]):
    v=R.get(x)
    if not v:continue
    k=kind(v);s=v[1];own=any(abs(y-e['y'])<=1 for y in v[4]);near=own and e['y'] not in v[4]
    # An article *about this dated thing* beats a famous name merely mentioned in the sentence.
    w={'h':.22,'p':.03,'v':.06,'x':.10}[k]
    if own: w={'h':.22,'p':.16,'v':.2,'x':.55 if 'Q11344' in v[2] else 1.0}[k]
    if near: w*=.6
    if k=='h' and v[0] in LIFE and not LIFE[v[0]][0]<=e['y']<=LIFE[v[0]][1]: w=.03   # mentioned, but not alive: not the subject
    sc=min(s,150)*w*(1 if n<2 else .8)
    if sc>best[0]:best=(sc,x,'x' if k=='x' and own else 'm' if k=='x' else k)
  return best
def regions(e,main):
  L=([main] if main else [])+[x for x in e['l'][:4] if x!=main];o=[]
  for x in L:
    v=R.get(x)
    if not v:continue
    g=list(dict.fromkeys(CO[k] for k in v[3] if k in CO))
    if len(g)>4:continue        # a world war or a border-straddling thing says nothing about *where*
    for k in g:
      if k not in o:o.append(k)
    if len(o)>=2:break
  return o[:3]
SUB={'music':[('opera',r'opera|zarzuela'),('popular',r'popular|musical thea|vaudeville')],}
rows=defaultdict(list)
for e in E:
  if not Y0<=e['y']<=Y1:continue
  if any(y==e['y'] and w in e['t'] for y,w in WRONG):continue
  s,m,k=score(e)
  if not m:continue
  rows[(e['b'],e['y'])].append((s,e,m,k))
out=defaultdict(list);seen={}
# The same thing listed under neighbouring years: keep it only where it scores best.
best={}
for (b,y),L in rows.items():
  for s,e,m,k in L:
    if k!='h' and s>best.get((b,m),(0,0))[0]: best[(b,m)]=(s,y)
for (b,y),L in rows.items():
  L.sort(key=lambda r:-r[0]);per=Counter();n=0
  for s,e,m,k in L:
    key=(b,m)
    if k!='h' and 0<abs(best[key][1]-y)<=2 and y not in R[m][4]:continue
    if per[m]>=3:continue                                         # no composer takes over a year
    per[m]+=1;n+=1
    t=re.sub(r'\s*\((?:c\.|approximate date|date unknown)\)','',re.sub(r'^(?:unknown dates?|date unknown|undated|dates? unknown)\s*[:–-]\s*','',e['t'],flags=re.I).replace(' – some dates approximate','')).lstrip('.,;: ');t=t[:1].upper()+t[1:]
    t=re.sub(r'\[\[(?:[^\[\]|]*\|)?|\]\]','',t)   # unclosed links in the source
    if len(t)>210:
      c=t[:210];i=max(c.rfind('. '),c.rfind('; '));t=c[:i+1] if i>90 else c[:c.rfind(' ')]+'…'
    d=e['d'] if not re.search('unknown|undated',e['d'],re.I) else ''
    out[b].append([y,round(s,1),t,m,''.join(c for c in regions(e,m) if c!='mt'),d,k,[x for x in e['l'][:5] if x!=m and R.get(x)][:3],DESC.get(m,'')])
    if n>=14:break
# --- lives
men=defaultdict(Counter)
for e in E:
  for x in e['l'][:3]:
    v=R.get(x)
    if v and v[1]>=35 and HUM in v[2]: men[x][e['b']]+=1
F='cache/lives.json'
if os.path.exists(F):B=json.load(open(F))
else:
  B={};ids=list({R[x][0] for x in men})
  for a in range(0,len(ids),300):
    for x in q('SELECT ?i (MIN(YEAR(?b0)) AS ?b) (MAX(YEAR(?d0)) AS ?d) WHERE{VALUES ?i{%s} ?i wdt:P569 ?b0;wdt:P570 ?d0} GROUP BY ?i'%' '.join('wd:'+i for i in ids[a:a+300])) or []:
      if 'b' in x and 'd' in x:B[x['i'].rsplit('/',1)[1]]=[int(x['b']),int(x['d'])]
  json.dump(B,open(F,'w'))
lives=defaultdict(dict)
for x,c in men.items():
  q_,s,_,ks,_=R[x]
  if q_ not in B:continue
  b0,d0=B[q_]
  if d0<Y0 or b0>Y1 or not 10<d0-b0<110:continue
  band,n=c.most_common(1)[0]
  if n<2:continue
  g=list(dict.fromkeys(CO[k] for k in ks if k in CO))[:3]
  old=lives[band].get(q_)
  if not old or len(x)<len(old[3]):lives[band][q_]=[b0,d0,s,x,''.join(g),DESC.get(x,'')]
os.makedirs('site/data',exist_ok=True)
for f in os.listdir('site/data'):
  if f[0]=='1': os.remove('site/data/'+f)   # eras.json, sets.json and about.json are not ours to delete
tot=0
for c in range(Y0,Y1+1,50):
  D=[[b]+r for b in out for r in out[b] if c<=r[0]<c+50]
  D.sort(key=lambda r:-r[2]);tot+=len(D)
  open(f'site/data/{c}.json','w').write('[\n'+',\n'.join(json.dumps(r,ensure_ascii=False,separators=(',',':')) for r in D)+'\n]')
L=[[b]+r for b in lives for r in sorted(lives[b].values(),key=lambda r:-r[2])[:700]]
open('site/data/lives.json','w').write('[\n'+',\n'.join(json.dumps(r,ensure_ascii=False,separators=(',',':')) for r in L)+'\n]')
print('entries',tot,{b:len(out[b]) for b in out},'lives',{b:len(lives[b]) for b in lives})
if __name__=='__main__':
  for a in(1545,1789,1855):
    for b in('world','music','science','literature','art','architecture'):
      print('##',a,b)
      for r in sorted([r for r in out[b] if a<=r[0]<a+10],key=lambda r:-r[1])[:9]:print('  ',r[0],r[1],r[4],r[2][:95],'→',r[3])
      print('   lives:',[(r[3],r[0],r[1]) for r in sorted(lives[b].values(),key=lambda r:-r[2]) if r[0]<a and r[1]>a+20][:8])
