from pathlib import Path
import re,sys,hashlib
from urllib.parse import unquote,urlsplit
from playwright.sync_api import sync_playwright
d=Path(__file__).resolve().parent
f=d.parent/'index.html'
with sync_playwright() as pw:
 edge=next(Path('C:/Program Files (x86)/Microsoft/Edge/Application').glob('msedge.exe'))
 b=pw.chromium.launch(executable_path=str(edge),headless=True)
 page=b.new_page(viewport={'width':1440,'height':940})
 errors=[]
 page.on('pageerror',lambda e: errors.append(str(e)))
 page.goto(f.as_uri())
 links=page.locator('a[href],img[src]').evaluate_all("aa=>aa.map(e=>e.href||e.src)")
 dup=page.evaluate("Array.from(document.querySelectorAll('[id]')).map(x=>x.id)")
 assert len(dup)==len(set(dup))
 broken=[]
 for u in links:
  z=urlsplit(u)
  if z.fragment:
   if z.fragment not in dup:broken.append(u)
  elif z.scheme!='file' or not Path(unquote(z.path).lstrip('/')).is_file():broken.append(u)
 print('links',len(links),len(set(links)),'broken',broken)
 page.set_default_timeout(2500)
 for width in [1440,390]:
  page.set_viewport_size({'width':width,'height':900})
  for i in (1,2,3):
   page.locator(f'label[for=tab{i}]').click()
   page.wait_for_timeout(90)
   assert page.locator('section.page:visible').get_attribute('id')==f'p{i}'
   issue=page.evaluate("""()=>[...document.querySelectorAll('.now, .card,.node,.refs,.route,.tabs,.mapbox,.hero,.scroll')].filter(e=> e.offsetWidth && e.closest('.archive')===null && (e.getBoundingClientRect().right>innerWidth+1 || (e.scrollWidth>e.clientWidth+2&&!e.matches('.scroll')))).map(e=>[e.className,e.scrollWidth,e.clientWidth]).slice(0,4)""")
   print(width,i,issue);assert not issue
   page.screenshot(path=d/f'{width}_{i}.png')
   if i==1:page.locator('#map').screenshot(path=d/f'map{width}.png')
   page.locator('#themeBtn').click()
   page.locator(f'#archive{i}>summary').click()
   assert page.locator(f'#archive{i}[open]').count()==1
   page.locator(f'#archive{i}>summary').click()
  page.evaluate('window.scrollTo(0,0)')
 page.set_viewport_size({'width':1300,'height':890})
 page.goto(f.as_uri()+'#workflow')
 page.locator('#map a[href="#compare"]').click()
 assert page.locator('#compare').is_visible()
 page.locator('#p2 .now a[href="#workflow"]').first.click()
 page.wait_for_timeout(120)
 page.locator('#expandMap').click()
 page.wait_for_function('document.fullscreenElement!==null')
 page.locator('#map a.node[href="#fit"]').click()
 page.wait_for_function('document.fullscreenElement===null')
 for key in ['per-subject','model-lineage','tab3','p2','tab1','supp','r5']:
  page.goto(f.as_uri()+'#'+key);page.wait_for_timeout(80)
  assert page.locator('#'+key).is_visible(),key
  if key=='per-subject':assert page.locator('details#per-subject[open]').count()
 for key in sorted({urlsplit(u).fragment for u in links if urlsplit(u).fragment}):
  page.goto(f.as_uri()+'#'+key)
  page.locator('#'+key).wait_for(state='visible')
 page.evaluate("() => Promise.all([...document.images].map(im=>{im.loading='eager';return im.decode()}))")
 assert page.locator('.proof img').count()==11
 assert page.evaluate("()=>[...document.images].every(im=>im.naturalWidth>0)")
 page.goto(f.as_uri()+'#param')
 page.locator('#p2 .duo:has(.proof)').first.screenshot(path=d/'figcheck.png')
 page.locator('#themeBtn').click()
 theme=page.locator('html').get_attribute('data-theme')
 page.reload()
 assert page.locator('html').get_attribute('data-theme')==theme
 print('images',page.locator('img').count(),'errors',errors)
 assert len(dup)==len(set(dup))
 b.close()
 assert not broken and not errors

