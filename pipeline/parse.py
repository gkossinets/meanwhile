"""Turn year-page wikitext into entries: {y,b(and),t(ext),l(inks),h(eading)}."""
import json,re,html
D=json.load(open('cache/raw_wikipedia.json'))
MON='January|February|March|April|May|June|July|August|September|October|November|December'
DATE=re.compile(rf'^(?:\d{{1,2}} )?(?:{MON}|Spring|Summer|Autumn|Winter)(?: \d{{1,2}})?$|^\d{{3,4}}(s)?$|^\d+ BC$',re.I)
SKIP=re.compile(r'birth|death|references|external links|further reading|see also|notes|sources|in fiction|world population|awards|bibliography|bands|citations',re.I)
def strip_t(s):
  s=re.sub(r'<!--.*?-->','',s,flags=re.S);s=re.sub(r'<ref[^>/]*/>','',s);s=re.sub(r'<ref[^>]*>.*?</ref>','',s,flags=re.S|re.I)
  s=re.sub(r'\{\{(?:lang|transliteration|nihongo)\|(?:[a-z-]+\|)?([^{}|]*)[^{}]*\}\}',r'\1',s,flags=re.I)
  s=re.sub(r'\{\{(?:circa|c\.)\|([^{}|]*)[^{}]*\}\}',r'c. \1',s,flags=re.I)
  s=re.sub(r'\{\{(?:ship|HMS|USS)\|([^{}|]*)\|?([^{}|]*)[^{}]*\}\}',r'\1 \2',s)
  s=re.sub(r'\{\{(?:OldStyleDate|sfrac|nowrap|abbr|ill|interlanguage link|illm)\|([^{}|]*)[^{}]*\}\}',r'\1',s,flags=re.I)
  for _ in range(5):
    n=re.sub(r'\{\{[^{}]*\}\}','',s,flags=re.S)
    if n==s:break
    s=n
  for _ in range(3): s=re.sub(r'\[\[(?:File|Image):(?:[^\[\]]|\[\[[^\[\]]*\]\])*\]\]','',s,flags=re.I)
  return s
def clean(s):
  L=[]
  def f(m):
    t,_,lab=m.group(1).partition('|');t=t.split('#')[0].strip().replace('_',' ')
    if t and not t.startswith((':','Category')) and not DATE.match(t):L.append(t[0].upper()+t[1:])
    return lab or t
  s=re.sub(r'\[\[([^\[\]]*)\]\]',f,s);s=re.sub(r'\[https?:\S+ ?([^\]]*)\]',r'\1',s)
  s=html.unescape(re.sub(r'<[^>]+>','',s)).replace("'''",'').replace("''",'')
  return re.sub(r'\s+',' ',s).replace('( ','(').replace(' ()','').replace(' ,',',').strip(' *:;–-'),list(dict.fromkeys(L))
LEAD=re.compile(rf"^(?:(?:c\. ?)?(?:by |before |after |early |late |mid-)?(?:{MON}|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept?|Oct|Nov|Dec)\.? ?\d{{0,2}}(?:st|nd|rd|th)?(?: ?[–—-] ?(?:(?:{MON}) )?\d{{0,2}})?(?: \([^)]*\))?|Date unknown|unknown dates?|undated)\s*[–—:,-]+\s*",re.I)
def entries(txt):
  h='';par=['','','',''];plinks=[[]]*4
  for line in strip_t(txt).split('\n'):
    m=re.match(r'^(=+)\s*(.*?)\s*=+\s*$',line)
    if m:
      if len(m.group(1))==2:h=re.sub(r'[\[\]]','',m.group(2)).split('|')[-1]
      sub=m.group(2) if len(m.group(1))>2 else ''
      skip=bool(SKIP.search(h) or SKIP.search(sub));continue
    m=re.match(r'^(\*+)\s*(.*)',line)
    if not m or not h or skip:continue
    d=min(len(m.group(1)),3);t,l=clean(m.group(2))
    lm=LEAD.match(t);date=''
    if lm:date=lm.group(0).strip(' –—:,-');t=t[lm.end():]
    dm=re.match(rf'^(\d{{1,2}} (?:{MON}))\b[ :–—-]*(?=\S)',t)
    if dm and not date:date=dm[1];t=t[dm.end():]
    par[d]=t;plinks[d]=l
    if d>1 and par[d-1] and len(par[d-1])<60:t=par[d-1].rstrip(':')+': '+t;l=plinks[d-1]+l
    if len(t)<14:continue
    yield h,t,l,date
if __name__=='__main__':
  BAND={'music':'music','science':'science','literature':'literature','art':'art','architecture':'architecture'}
  out=[]
  for title,v in D.items():
    if not v or v.lstrip().lower().startswith('#redirect'):continue
    y=int(title[:4]);b=BAND.get(title.split(' in ')[-1],'world')
    for h,t,l,date in entries(v):
      if DATE.match(t) or re.match(rf'^(?:{MON})\b.{{0,4}}$',t):continue
      out.append(dict(y=y,b=b,t=t,l=l[:6],h=h,d=date))
  # Decade pages are reached from ten different years: trust a leading year, else a year heading, else drop.
  from collections import defaultdict
  yrs=defaultdict(set)
  for e in out: yrs[(e['b'],e['t'])].add(e['y'])
  seen=set();keep=[]
  for e in out:
    m=re.match(r'^(?:c\. ?|by |before |after )?(1[4-9]\d\d)(?:[–-]\d{2,4})?\s*(?:[:–—-]|$)\s*',e['t'])
    many=len(yrs[(e['b'],e['t'])])>1
    if m and abs(int(m[1])-e['y'])<12: e['y']=int(m[1]);e['t']=e['t'][m.end():]
    elif many and re.match(r'^1[4-9]\d\d$',e['h']): e['y']=int(e['h'])
    elif many and e['b'] in('architecture','art','music','science'): continue
    k=(e['b'],e['y'],e['t'])
    if k in seen or len(e['t'])<14: continue
    seen.add(k);keep.append(e)
  out=keep
  json.dump(out,open('cache/entries.json','w'))
  from collections import Counter
  print(Counter(e['b'] for e in out),len({x for e in out for x in e['l'][:5]}))
  import random;random.seed(4)
  for b in set(e['b'] for e in out):
    print('##',b)
    for e in random.sample([e for e in out if e['b']==b],7):print('  ',e['y'],e['d'],'|',e['t'][:170],'|',e['l'][:4])
