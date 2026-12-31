"""Browser smoke test: python3 tests.py [screenshot folder]. Needs `pip install playwright` and Chromium."""
import glob,json,subprocess,sys,time
from playwright.sync_api import sync_playwright
out=sys.argv[1] if len(sys.argv)>1 else None
srv=subprocess.Popen([sys.executable,'-m','http.server','8765','-d','site'],stdout=-3,stderr=-3);time.sleep(1)
def shot(p,n):
  if out:p.screenshot(path=f'{out}/{n}.png')
try:
 with sync_playwright() as p:
  try:b=p.chromium.launch()
  except Exception:b=p.chromium.launch(executable_path=glob.glob('/opt/pw-browsers/chromium*/chrome-linux*/chrome')[0])
  g=b.new_page(viewport={'width':1360,'height':860});er=[];g.on('pageerror',lambda e:er.append(str(e)))
  g.route('**/api/rest_v1/page/summary/**',lambda r:r.fulfill(json={'extract':'LIVE introduction.'}))
  g.goto('http://localhost:8765');g.wait_for_selector('.ev');g.wait_for_timeout(1200)
  assert g.locator('.er').count()>5,'eras missing'
  g.locator('.ev',has_text='Council of Trent').first.hover();g.wait_for_timeout(500);t=g.locator('#tip').inner_text();print('TIP',t);assert '1545' in t;shot(g,'hover')
  g.locator('.er span',has_text='Renaissance polyphony').hover();g.wait_for_timeout(500);t=g.locator('#tip').inner_text();print('ERA',t[:90]);assert 'polyphony' in t
  g.locator('.ev').filter(has_text='Robin').or_(g.locator('#side button').nth(3)).first.hover();g.wait_for_timeout(500);print('LIVE',g.locator('#tip').inner_text()[-120:])
  g.mouse.move(5,5);g.wait_for_timeout(100);assert g.locator('#tip').is_hidden()
  k=g.locator('#knob').bounding_box();cx,cy=k['x']+48,k['y']+48
  g.mouse.move(cx+30,cy);g.mouse.down();g.mouse.move(cx,cy+30,steps=5);g.mouse.up();assert g.input_value('#yr')!='1550'
  S=json.load(open('site/data/sets.json'))
  for i,s in enumerate(S):
    g.click('#sets');g.locator('#setlist button').nth(i).click();g.wait_for_timeout(700)
    assert g.input_value('#yr')==str(s['year'])
    vis=g.evaluate("""()=>{const v=document.getElementById('scr').getBoundingClientRect();return [...document.querySelectorAll('.band')].map(b=>b.ariaLabel+' '+[...b.querySelectorAll('.ev')].filter(e=>{const r=e.getBoundingClientRect();return r.right>v.left&&r.left<v.right}).length)}""")
    print(s['name'],vis);assert len(vis)==len(s['bands']);shot(g,f'set{i}')
  g.click('#eras');g.wait_for_timeout(200);assert g.locator('.er').count()==0
  g.locator('.ev').nth(3).dispatch_event('click');assert g.locator('#card a').count()>0
  # links: a view survives the round trip, and visiting one does not overwrite saved bands
  U='http://localhost:8765/';H='#y1637-50-qopera-music-it-qSaint0002dSa000ebns-world-non-noeras'
  names="[...document.querySelectorAll('.band')].map(b=>b.ariaLabel+'/'+b.querySelector('select').value)"
  c=b.new_context(permissions=['clipboard-read','clipboard-write'],viewport={'width':1360,'height':860});v=c.new_page();v.on('pageerror',lambda e:er.append(str(e)))
  v.goto(U+H);v.wait_for_selector('.ev');v.wait_for_timeout(900)
  assert v.evaluate(names)==['opera/all','Music/it','Saint-Sa\u00ebns/all','World events/non'],v.evaluate(names)
  assert v.input_value('#yr')=='1637' and v.locator('.er').count()==0 and v.evaluate('location.hash')==H,v.evaluate('location.hash')
  assert v.evaluate("localStorage.getItem('meanwhile-1')") is None
  v.click('#share');v.wait_for_timeout(200);assert v.evaluate('navigator.clipboard.readText()')==U+H;shot(v,'share')
  v.locator('.band .x').nth(0).click();v.wait_for_timeout(500);assert v.evaluate('location.hash')==H.replace('-qopera','') and v.evaluate("localStorage.getItem('meanwhile-1')")
  v.evaluate("location.hash='#y1789-10-art-fr'");v.wait_for_timeout(600);assert v.evaluate(names)==['Art/fr'] and v.input_value('#yr')=='1789'
  v.goto('about:blank');v.goto(U+'#y9999-10-constructor-toString-q003cimg0020src003dx003e-zz');v.wait_for_selector('.band');v.wait_for_timeout(500);assert v.input_value('#yr')=='1900' and v.locator('.band').count()==1 and v.locator('.band img').count()==0
  v.goto('about:blank');v.goto(U+'#nonsense');v.wait_for_selector('.ev')
  m=b.new_page(viewport={'width':390,'height':780});m.on('pageerror',lambda e:er.append(str(e)));m.goto('http://localhost:8765');m.wait_for_timeout(1800);shot(m,'phone');assert m.evaluate('document.documentElement.scrollWidth')==390
  assert not er,er;print('PASS')
finally:srv.kill()
