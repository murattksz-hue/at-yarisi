from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
import os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent/'web')
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
s=ThreadingHTTPServer(('127.0.0.1',0),Handler)
Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 page=b.new_page(viewport={'width':375,'height':810},is_mobile=True,has_touch=True)
 page.set_default_timeout(5000)
 errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on("console",lambda m:print(m.text[:200]) if m.type=='error' else None)
 page.route('https://**',lambda r:r.fulfill(status=404,body='{}'))
 page.goto('http://127.0.0.1:'+str(s.server_port)+'/')
 page.locator('#date').fill('2026-12-15')
 page.wait_for_selector('.row')
 page.wait_for_timeout(400)
 page.evaluate('document.activeElement.blur()')
 page.screenshot(path='/tmp/mobile.png')
 def press(selector):page.locator(selector).first.click()
 assert page.locator('.row').count()==8
 press('[data-value="Antalya"]')
 assert page.locator('.row').count()==7
 press('.row')
 press('[data-do="save"]')
 press('[data-value="watch"]')
 assert page.locator('.row').count()==1
 press('[data-value="report"]')
 press('[data-do="date"]')
 page.wait_for_selector('.stat')
 print(page.locator('.stat').inner_text())
 press('[data-value="market"]')
 page.locator('.row').nth(2).click()
 press('[data-do="metric"][data-value="2"]')
 page.wait_for_selector('.chart')
 page.screenshot(path='/tmp/market.png')
 press('[data-value="rank"]')
 press('summary')
 page.screenshot(path='/tmp/detail.png')
 for width in [320,360,412,600]:
  page.set_viewport_size({'width':width,'height':800})
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
 assert not errors,errors
 print('PASS')
 b.close()
