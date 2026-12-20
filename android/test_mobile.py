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
 page=b.new_page(service_workers='block',viewport={'width':375,'height':810},is_mobile=True,has_touch=True)
 page.set_default_timeout(5000)
 errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on("console",lambda m:print(m.text[:200]) if m.type=='error' else None)
 import re
 page.route(re.compile('^https://'),lambda r:r.fulfill(status=404,body='{}'))
 page.clock.install(time='2026-12-15T08:00:00Z')
 page.goto('http://127.0.0.1:'+str(s.server_port)+'/')
 page.locator('#date').fill('2026-12-15')
 page.wait_for_selector('.row')
 page.wait_for_timeout(400)
 page.evaluate('document.activeElement.blur()')
 page.screenshot(path='/tmp/mobile.png')
 def press(selector):page.locator(selector).first.click()
 assert page.locator('.row').count()==8
 press(".row")
 info=page.locator(".raceInfo").inner_text()
 for value in ["SATIŞ 1","2100 m","Sentetik","3 ve Yukarı İngilizler","9 at","385.000 TL","2.11.11","58 Kg","İngiliz Satış","Sürpriz"]:assert value in info,info
 assert "0 °C" not in info
 page.screenshot(path="/tmp/race.png")
 press("[data-do=tab][data-value=market]")
 assert page.locator('[data-do=metric][data-value="1"]').count()==0
 assert page.locator(".raceInfo").inner_text()==info
 press("[data-do=tab][data-value=rank]")
 assert "Ön risk · Orta" in page.locator(".risk").inner_text()
 assert page.evaluate("""() => preliminary([60,40]).sinif==='düşük' && preliminary([60,8,8,8,8,8]).sinif==='yüksek' && !preliminary([20,NaN]) && riskPanel({dailyRisk:{sinif:'yüksek'}},[]).includes('Risk · Yüksek')""")
 info_card=page.locator("summary").filter(has_text="INFORMACTION").first
 for value in ["MYBOYCHARLIE","CHARDONNAY","VICTORY GALLOP","Anne tarafından dede","Yeterli kayıt yok","Belirgin mesafe üstünlüğü yok","Tek bir mesafe","2100 m için uygunluk","Uygun","9/20"]:
  assert value in info_card.inner_text(),info_card.inner_text()
 assert page.evaluate("""() => [[4,4,'Yetersiz veri'],[5,0,'Zayıf'],[5,1,'Orta'],[5,2,'Uygun']].every(([n,p,t])=>distanceFit({mesafe:2100,bugun:[n,0,p]},2100).includes(t))""")
 info_card.evaluate("e=>e.scrollIntoView({block:'start'})")
 page.evaluate("scrollBy(0,-28)")
 page.screenshot(path='/tmp/soy8.png')
 closed=page.locator("summary").filter(has_text="SIR AT").first.inner_text()
 for value in ["KANEKO","DREAM OF MY LOVE","TRADE FAIR","Tek bir mesafe"]:assert value in closed,closed
 assert "1401–1799 m" in page.locator("summary").filter(has_text="MY INVENTION").first.inner_text()
 press(".risk")
 assert "1. altılı AGF" in page.locator("#riskInfo").inner_text()
 press(".risk")
 page.locator(".risk").evaluate("e=>e.scrollIntoView({block:'start'})")
 page.evaluate("scrollBy(0,-12)")
 page.screenshot(path="/tmp/risk4.png")
 assert page.evaluate("""() => {
 const a={raw:{AGF1:'9,4',AGF2:30}},b={raw:{AGF1:20,AGF2:12}}
 const label=agfPosition(a,[a,b])
 if(!label.includes('1. altılı · AGF’de 2. sırada · %9,40')||!label.includes('2. altılı · AGF’de 1. sırada'))return false
 if(!agfPosition(a,[a,{}],[1]).includes('bekleniyor'))return false
 if(!agfPosition(a,[a,a,b],[1]).includes('2. sırada'))return false
 a.raw.AGFSIRA1=3
 return agfPosition(a,[a,b],[1])==='AGF’de 3. sırada · %9,40'
 }""")
 assert 'AGF’de' in closed
 page.screenshot(path='/tmp/agf14.png')
 page.locator("summary").filter(has_text="MY INVENTION").first.evaluate("e=>e.scrollIntoView({block:'center'})")
 page.screenshot(path="/tmp/my4.png")
 page.locator("summary").filter(has_text="SIR AT").first.click()
 first=page.locator("details[open]").first.inner_text()
 for expected in ["KANEKO","İngiliz","%17,16","24 / 2 / 7","%40,30"]:assert expected in first,first
 page.locator("summary").filter(has_text="SIR AT").first.evaluate("e=>e.scrollIntoView({block:'start'})")
 page.set_viewport_size({"width":375,"height":960})
 page.evaluate("scrollBy(0,-20)")
 page.screenshot(path="/tmp/horse.png")
 movement=page.locator("details").filter(has_text="Yarış içi hareketler").first
 movement.evaluate("e=>e.open=true")
 heading=movement.get_by_text("Yarış içi hareketler",exact=True)
 heading.evaluate("e=>e.scrollIntoView({block:'start'})")
 assert 'Video ' in movement.inner_text()
 page.screenshot(path="/tmp/move15.png")
 assert page.evaluate("""() => {
 const marks=formHistory(formDB,day,'FLYING JO').marks
 return marks.some(m=>m[0]===20261115&&m[1]==='atak') &&
 !formHistory(formDB,'2026-11-15','FLYING JO').marks.some(m=>m[0]>=20261115)
 }""")
 assert page.evaluate("""() => {const r=mergeProgram({atlar:[]},{checked:"09:24",kosular:[{NO:1,atlar:[{AD:"Test",JOKEYADI:"Yeni",ONCEKI_PROGRAM_JOKEY:"Eski",AGF1:"5"},{AD:"B"}]}]},1);return rider(r.atlar[0]).includes("Eski → Yeni")&&coverage(r).includes("1/2")}""")
 press("[data-do=back]")
 press('[data-value="Antalya"]')
 assert page.locator('.row').count()==7
 press('.row')
 assert "Altılı dışında" in page.locator("#content").inner_text()
 press('[data-do="save"]')
 press('[data-value="watch"]')
 assert page.locator('.row').count()==1
 press('[data-value="report"]')
 assert "15 tahmin" in page.locator("#content").inner_text()
 assert page.locator(".raceScore").count()==15
 assert page.locator(".raceScore .pick > .between:not(:first-child)").count()==45
 press(".raceScore summary")
 first=page.locator(".raceScore").first.inner_text()
 for name in ["1. MY INVENTION","2. INFORMACTION","3. SIR AT"]:assert name in first,first
 page.evaluate("document.querySelector('#toast').textContent=''")
 page.locator(".raceScore").first.evaluate("e=>e.scrollIntoView({block:'start'})")
 page.screenshot(path='/tmp/top3.png')
 press('[data-do="date"]')
 page.wait_for_selector('.stat')
 print(page.locator('.stat').all_inner_texts())
 assert page.locator('.stat').count()==3
 card=page.locator('.raceScore').filter(has=page.locator('.pick .won')).first
 card.locator('summary').click()
 assert card.locator('.forecast>b .won').inner_text() in card.locator('.pick .won').first.inner_text()
 assert card.locator('.won').evaluate_all("els=>els.every(e=>getComputedStyle(e).color==='rgb(113, 237, 152)')")
 card.evaluate("e=>e.scrollIntoView({block:'start'})")
 page.screenshot(path='/tmp/winner10.png')
 assert page.locator(".raceScore .pick").evaluate_all("els=>els.every(e=>e.children.length===4)")
 assert 'AL SAROUT' in page.locator('.raceScore').first.inner_text()
 assert page.evaluate('''() => {
 const raw={kosular:[{NO:'1',TARIH:'14/12/2026',atlar:[{AD:'AL SAROUT',SONUC:'1',GANYAN:'5,85'}]}]}
 return resultsFor(raw,'Bursa',day,data.plan.Bursa)['Bursa|1']['AL SAROUT'][0]===1 && !Object.keys(resultsFor(raw,'Bursa','2026-12-15',data.plan.Bursa)).length
 }''')
 page.evaluate("document.querySelector('#toast').textContent='';scrollTo(0,0)")
 page.screenshot(path='/tmp/score6.png')
 plot=page.locator('.racePlot[data-key="Bursa|3"]')
 plot.locator('select').select_option(label='AVCI OĞLUM')
 plot.locator('.steps12 button').nth(3).click()
 assert '14:50' in plot.inner_text(),plot.inner_text()
 assert 'TL' in plot.locator('.reading12').inner_text()
 pair=plot.locator('.agfPair').inner_text()
 assert 'Sabah AGF' in pair and '14:57' in pair,pair
 assert page.evaluate('''() => {
 const samples=[{left:40,map:{A:[22,10,"4,50",false]}},
  {left:12,map:{A:[23,11,null,false]}},{left:9,map:{A:[50,1,2,false]}}]
 return marketPoint(samples,'A',0,10,0).value===23 &&
  marketPoint(samples,'A',2,10,0).value===4.5 &&
  marketPoint(samples,'A',1,30,0).value===10 &&
  !marketPoint(samples,'A',1,30,31) && !marketPoint(samples,'A',1,60,0) &&
  !marketPoint([...samples,{left:5,map:{A:[1,1,2,true]}}],'A',0,5,0)
 }''')
 plot.locator('svg').click(position={'x':2,'y':60})
 assert plot.locator('.on').last.inner_text()=='Sabah'
 assert plot.locator('.agfPair').inner_text()==pair
 assert page.evaluate('''() => {
  const k='Bursa|3',start=moment(k)
  const rows=[{ad:'A',agf:.32},{ad:'B',agf:.68}]
  const samples=[{left:3,clock:'14:57',map:{A:[58,12],B:[42,88]}},{left:0,clock:'15:00',map:{A:[90,90]}}]
  const a=agfPair(k,rows,'A',1,[1,2],{},samples,start)
  const b=agfPair(k,rows,'A',2,[1,2],{am:{A:[32,14],B:[68,86]}},samples,start)
  return a.html.includes('2. favori')&&a.html.includes('1. favori')&&a.html.includes('+26,00')&&
   b.base===14&&b.current===12&&b.html.includes('düştü')
 }''')
 for width in [320,375]:
  page.set_viewport_size({'width':width,'height':860})
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
 plot.locator('.steps12 button').nth(3).click()
 plot.locator('..').locator('..').evaluate("e=>e.scrollIntoView({block:'start'})")
 page.screenshot(path='/tmp/plot12.png')
 plot.locator('.boards button').first.click()
 assert plot.locator('select').input_value()=='GÜROBASI'
 plot.locator('.steps12 button').last.click()
 assert 'Kayıt yok' in plot.inner_text()
 press('.raceLink')
 assert 'Kazanan' in page.locator('.forecast').inner_text()
 assert page.locator('.formPanel .between').count()==3
 page.locator('.formPanel').evaluate("e=>e.scrollIntoView({block:'start'})")
 page.screenshot(path='/tmp/form13.png')
 press('[data-do=back]')
 press('[data-value="market"]')
 page.locator('.row').nth(2).click()
 press('[data-do=tab][data-value="market"]')
 page.wait_for_selector('.change')
 text=page.locator('.change').first.inner_text()
 for value in ['Dondurulan','60 dk','30 dk','10 dk','5 dk','1 dk','puan']:assert value in text,text
 page.locator('[data-do=tab][data-value="market"]').evaluate("e=>e.scrollIntoView({block:'start'})")
 page.evaluate("document.querySelector('#toast').textContent=''")
 page.screenshot(path='/tmp/trend5.png')
 assert page.evaluate('''() => {
  const name=horses(race)[0].ad
  const samples=['12:59','13:00','13:45','14:00','14:30','14:50','14:55','14:59','15:00'].map((t,i)=>[t,{[name]:[i+1]}])
  const view=document.createElement('div')
  view.innerHTML=trends(race,[1],samples)
  const card=view.querySelector('.change').textContent
  return opening('Bursa')===780&&due16('Bursa',780)&&!due16('Bursa',779)&&due16('Bursa',899)&&
   ['13:00','14:00','14:30','14:50','14:55','14:59'].every(t=>card.includes(t))&&!card.includes('12:59')&&!card.includes('15:00')
 }''')
 assert page.evaluate('''() => {
  const name=horses(race)[0].ad
  const mock=[['14:50',{[name]:[12]}],['14:57',{[name]:[14]}],['15:00',{[name]:[70]}]]
  const html=trends(race,[1],mock)
  return html.includes('Hızlı AGF artışı') && !html.includes('%70,00') && html.includes('Kayıt yok')
 }''')
 press('[data-do=tab][data-value=market]')
 def check_quote(unit,path):
  quote=page.locator('.quote').first
  assert unit in quote.inner_text()
  if unit=='%':
   assert quote.locator('.chart').count()==1 and 'İlk koşuya 60 dk' in quote.inner_text()
  else:assert quote.locator('.readings strong').count()==2
  page.locator('[data-do=metric]').first.evaluate("e=>e.scrollIntoView({block:'start'})")
  page.screenshot(path=path)
 check_quote('%','/tmp/agf10.png')
 press('[data-do="metric"][data-value="2"]')
 check_quote(' TL','/tmp/ganyan10.png')
 page.wait_for_selector('.chart')
 page.screenshot(path='/tmp/market.png')
 press('[data-value="rank"]')
 press('summary')
 page.screenshot(path='/tmp/detail.png')
 for width in [320,360,412,600]:
  page.set_viewport_size({'width':width,'height':800})
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
 page.locator('#date').fill('2026-12-08')
 page.wait_for_selector('[data-value="Adana|4"]')
 press('[data-value="Adana|4"]')
 press('[data-do=tab][data-value="market"]')
 assert 'Dondurulan' in page.locator('.change').first.inner_text()
 press('[data-do=metric][data-value="1"]')
 assert 'eBayi TAM' in page.locator('.change').first.inner_text()
 assert page.evaluate("deltaText(-2.55).includes('-2,55') && deltaText(3).includes('+3,00')")
 assert page.evaluate("""() => {
 const names=data.cards[race].atlar.map(a=>a.ad)
 const item={at:day+'T10:00:00+03:00',start:data.plan.Adana[4],special:names,p:Object.fromEntries(names.map(n=>[n,1/names.length]))}
 const model={trained:day+'T04:23:00+03:00',day,through:'2026-12-07',races:42001,cards:{[race]:item}}
 acceptModel(model)
 if(archivePick(race)?.label!=='Karma aday')return false
 acceptModel(null)
 if(modelOnline||!archivePick(race))return false
 item.at=day+'T23:00:00+03:00'
 if(archivePick(race))return false
 item.at=day+'T10:00:00+03:00'
 delete item.p[names[0]]
 return !archivePick(race)
 }""")
 n=page.evaluate('loading')
 page.evaluate("resumeUpdates();resumeUpdates()")
 page.wait_for_timeout(650)
 assert page.evaluate("loading")==n+1
 page.clock.set_fixed_time('2026-12-15T21:01:00Z')
 page.route('**/denetim/sonuc/2026-12-15.json*',lambda r:r.fulfill(json={'Adana|1':{'MY INVENTION':[1,'3,00']}}))
 page.reload()
 page.wait_for_selector('.raceScore')
 assert page.evaluate("waiting && day==='2026-12-15' && page==='report'")
 assert 'Bugünün yarış programı bekleniyor' in page.locator('.notice').inner_text()
 page.wait_for_selector('.raceScore .won')
 page.screenshot(path='/tmp/night11.png')
 page.route('**/plan/2026-12-16.json*',lambda r:r.fulfill(json={'kosular':{}}))
 page.evaluate('checkUpdates()')
 assert page.evaluate('waiting')
 page.route('**/plan/2026-12-16.json*',lambda r:r.fulfill(json={'kosular':{'Adana':{'1':'14:00'}}}))
 page.evaluate('checkUpdates()')
 assert page.evaluate("!waiting && day==='2026-12-16' && page==='program' && !Object.keys(data.finish).length")
 page.wait_for_selector('.row')
 assert page.evaluate('''() => {
  data.plan.Adana={1:'14:00',2:'14:30',8:'17:30'}
  const make=t=>({checked:t,kosular:[1,2,8].map(NO=>({NO,atlar:[{AD:'A',AGF1:35},{AD:'B',AGF1:65}]}))})
  for(const no of [1,2,8])data.cards['Adana|'+no]={atlar:[]}
  applyMeeting('Adana',make('12:59'))
  if(data.cards['Adana|8'].series.length)return false
  for(const t of ['13:00','16:30','17:00','17:20','17:25','17:29','17:30']){
   if(t!=='17:30'&&!due16('Adana',minutes16(t)))return false
   applyMeeting('Adana',make(t))
  }
  const last=data.cards['Adana|8'].series
  return data.cards['Adana|1'].series.length===1&&last.length===6&&last.every(([t,v])=>v.A[0]===35&&v.B[0]===65)
 }''')
 assert not errors,errors
 print('PASS')
 b.close()
