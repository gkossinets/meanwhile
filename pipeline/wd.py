import requests,time,sys
S=requests.Session();S.headers.update({'User-Agent':'MeanwhileBrowser/0.1 (prototype; https://github.com/gkossinets)','Accept':'application/sparql-results+json'})
def q(s,tries=3):
  for i in range(tries):
    try: r=S.post('https://query.wikidata.org/sparql',data={'query':s},timeout=90)
    except requests.RequestException as e: print('  ! retry',type(e).__name__,file=sys.stderr); time.sleep(8); continue
    if r.status_code==200:
      return [{k:v['value'] for k,v in b.items()} for b in r.json()['results']['bindings']]
    print('  !',r.status_code,r.headers.get('Retry-After'),r.text[-150:].replace('\n',' '),file=sys.stderr)
    if r.status_code not in (429,502,503) and i: break
    time.sleep(int(r.headers.get('Retry-After') or 10)+1)
  return None
