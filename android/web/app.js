'use strict'
const $=s=>document.querySelector(s)
const esc=x=>String(x??'—').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))
const num=x=>x==null||x===''?NaN:Number(String(x).replace(',','.'))
const pct=x=>Number.isFinite(num(x))?'%'+(num(x)*100).toFixed(1).replace('.',','):'—'
const tz={timeZone:'Europe/Istanbul'}
const today=()=>new Date().toLocaleDateString('sv-SE',tz)
const time=()=>new Date().toLocaleTimeString('tr-TR',{...tz,hour:'2-digit',minute:'2-digit'})
const icons={program:'M3 5H21V21H3ZM3 10H21M8 3V7M16 3V7M7 14H10M14 14H17M7 17H10',
market:'M3 3V21H21M6 16L11 10L15 13L21 5M16 5H21V10',
picks:'M4 6L6 8L9 4M12 6H21M4 13L6 15L9 11M12 13H21M4 20H21',report:'M4 20V13H8V20ZM10 20V4H14V20ZM16 20V9H20V20Z',
reload:'M20 10A8 8 0 1 0 19 17M20 4V10H14',next:'M9 6L15 12L9 18',back:'M15 6L9 12L15 18'}
const icon=id=>'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="'+icons[id]+'"/></svg>'
const labels={program:'Program',market:'AGF',picks:'Koşu Tahminleri',report:'Karne'}
let page='program',day=today(),hip='',race='',tab='rank',data={},archive={},loading=0,marketId=0
const repo='murattksz-hue/at-yarisi', branch='ccr-3087f440-aokn7a'
const url='https://raw.githubusercontent.com/'+repo+'/'+branch+'/veri/'
const encoded=path=>path.split('/').map(encodeURIComponent).join('/')
async function get(path,absolute=false){
 const c=new AbortController(), timer=absolute&&['video.json','archive.json','profiles.json','style-data.json'].includes(path)?null:setTimeout(()=>c.abort(),12000)
 try{
  const res=await fetch(absolute?path:url+encoded(path)+'?t='+Date.now(),{signal:c.signal,cache:'no-store',credentials:'omit'})
  if(!res.ok)return null
  return await res.json()
 }catch{return null}finally{clearTimeout(timer)}
}
function notify(msg){$('#toast').textContent=msg;clearTimeout(notify.timer);notify.timer=setTimeout(()=>$('#toast').textContent='',3500)}
function cache(){
 try{localStorage.setItem('recent8',JSON.stringify({day,data}))}catch{notify('Telefonda kayıt alanı yetersiz.')}
}
function updateStatus(msg){$('#status').textContent=msg}
function pickHip(){if(!data.plan?.[hip])hip=Object.keys(data.plan||{})[0]||''}
const android=location.hostname==='appassets.androidplatform.net'
let profiles={}
async function readAlerts(){
 if(!android)return
 const state=await get('/alerts.json',true)
 if(state){
  $('#alerts').hidden=false
  $('#alerts').textContent=state.enabled?'Jokey bildirimleri açık · Kapat':'Jokey bildirimlerini aç'
 }
}
readAlerts()
document.addEventListener('visibilitychange',()=>{if(!document.hidden)readAlerts()})
function programFor(h,d,kind='program'){
 const city=h.replace(/ı/g,'i').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toUpperCase()
 return get('/'+kind+'/'+d.replace(/-/g,'')+'/'+city+'.json',true)
}
function mergeProgram(card,program,no){
 const races=program?.kosular||[],race=races.find(x=>x.NO==no)
 if(!race?.atlar?.length)return card
 const starts=races.filter(x=>/6['’]L[Iİ] GANYAN/i.test(x.BAHISLER_TR))
 const scope=starts.length?starts.map((x,i)=>no>=+x.NO&&no<+x.NO+6?i+1:0).filter(Boolean):null
 const atlar=race.atlar.filter(x=>!x.KOSMAZ).map(raw=>{
  const old=card.atlar.find(a=>a.ad===raw.AD||(raw.KOD&&a.raw?.KOD===raw.KOD))||{}
  return {...old,raw,ad:old.ad||raw.AD,no:raw.NO,jokey:raw.JOKEYADI,kilo:raw.KILO,hp:raw.HANDIKAP}
 })
 const irk=['Arap','İngiliz'].find(b=>race.GRUP_TR?.includes(b))
 return {...card,conditions:{GRUP_TR:race.GRUP_TR,BILGI_TR:race.BILGI_TR,ENIYIDERECE:race.ENIYIDERECE,ikramiyeler:race.ikramiyeler,DOVIZ:race.DOVIZ},weather:program.hava||{},atlar,scope,altiliStart:starts.findIndex(x=>+x.NO===+no)+1,source:program.checked,tip:{...card.tip,irk:irk||card.tip?.irk,tur:race.CINSDETAY_TR,mesafe:race.MESAFE,pist:race.PISTADI_TR}}
}
const price=v=>Number.isFinite(num(v))?'%'+num(v).toFixed(2).replace('.',','):'—'
function coverage(r){
 if(!r?.source)return ''
 if(r.scope?.length===0)return '<p>Altılı dışında · AGF yok</p>'
 const legs=r.scope||[1,2].filter(i=>r.atlar.some(a=>price(a.raw?.['AGF'+i])!=='—'))
 return '<p>eBayi · '+esc(r.source)+'<br>'+(legs.map(i=>i+'. altılı · '+r.atlar.filter(a=>price(a.raw?.['AGF'+i])!=='—').length+'/'+r.atlar.length+' at').join(' &nbsp; ')||'AGF bekleniyor')+'</p>'
}
function rider(a){
 const prev=a.raw?.ONCEKI_PROGRAM_JOKEY
 return prev?'<strong class="gold">Jokey değişti · '+esc(prev)+' → '+esc(a.jokey)+'</strong>':''
}
function distanceLabel(t){
 return ({kisa:'Kısa · 1400 m ve altı',orta:'Orta · 1401–1799 m',uzun:'Uzun · 1800 m ve üzeri',
  karma:'Tek bir mesafe öne çıkmıyor',nötr:'Belirgin mesafe üstünlüğü yok',belirsiz:'Henüz netleşmedi'})[t]||'Yeterli kayıt yok'
}
function distanceFit(d,meters){
 const m=num(meters)||num(d.mesafe)
 if(!(m>0))return '<div class="fit">Koşu mesafesi bekleniyor</div>'
 const heading='<div class="fit"><b>'+m+' m için uygunluk</b>'
 const [starts,wins,placed]=Array.isArray(d.bugun)?d.bugun:[]
 if(m!==num(d.mesafe)||![starts,wins,placed].every(Number.isInteger)||wins<0||placed<wins||starts<placed)
  return heading+' · Mesafe kaydı yok</div>'
 const ratio=starts?placed/starts:0
 const level=starts<5?'Yetersiz veri':ratio>=.4?'Uygun':ratio>=.2?'Orta':'Zayıf'
 const color=starts<5?'':ratio>=.4?'level0':ratio>=.2?'level1':'level2'
 return heading+' · <strong class="'+color+'">'+level+'</strong><br>'+
  (m-200)+'–'+(m+200)+' m · '+starts+' yarış · '+wins+' galibiyet<br>'+
  (starts?'İlk 3 · '+placed+'/'+starts+' ('+pct(ratio)+')':'Bu aralıkta yarış yok')+'</div>'
}
function displayCode(a){
 return a.raw?.KOD||formDB.ids?.[a.ad]||profiles.ids?.[a.ad]
}
function pedigree(a,r){
 const family=profiles.family?.[a.ad]
 const known=family&&(!family.ilk_gorulme||family.ilk_gorulme<=day)&&(!a.raw?.KOD||!family.code||String(a.raw.KOD)===String(family.code))?family:{}
 const x=a.raw||{},d=a.distance||{},p=profiles.at?.[displayCode(a)]
 const age=String(x.YAS||a.sicil?.yas||'').trim().toLocaleLowerCase('tr').split(/\s+/)
 const sex={a:'Aygır',k:'Kısrak',e:'Erkek tay',d:'Dişi tay',g:'İğdiş'}[age[2]]
 const breed=r?.tip?.irk||r?.grup?.irk||r?.programBreed
 const identity=[breed,age[0].replace(/y$/,' yaş'),sex].filter(Boolean).join(' · ')
 const names=[['baba','Baba'],['anne','Anne'],['annebaba','Anne tarafından dede']].map(([key,label])=>{
  const name=x[key.toUpperCase()]||d[key]||known[key==='annebaba'?'anne_babasi':key]
  const tip=name&&((name===d[key]&&d[key+'_tip'])||profiles[key]?.[name])
  return '<div class="ancestor"><small>'+label+'</small> '+esc(name||'Bilinmiyor')+
   '<div class="tendency">'+distanceLabel(tip)+'</div></div>'
 }).join('')
 const tip=d.tip||(p?.[0]<day?p[1]:null)
 return '<div class="pedigree"><b class="gold">'+esc(identity)+'</b>'+
  '<div class="family">Soyun mesafe eğilimi</div>'+names+
  '<div class="fit">Atın kendi mesafe eğilimi<br><b>'+distanceLabel(tip)+'</b></div>'+
  distanceFit(d,num(r?.tip?.mesafe)||r?.grup?.mesafe)+'</div>'
}
function preliminary(values,source){
 if(values.length<2||values.some(v=>!Number.isFinite(v)||v<0))return null
 const total=values.reduce((s,v)=>s+v,0)
 if(total<99||total>101)return null
 const ps=values.filter(v=>v*10<total).reduce((s,v)=>s+v,0)/total
 return {sinif:ps>0.31?'yüksek':ps>0.198?'orta':'düşük',favori:Math.max(...values)/total,ps,source}
}
const riskLevels=['düşük','orta','yüksek']
function ownLimit(values){
 const level=riskLevels.indexOf(preliminary(values)?.sinif)
 return level<0?3:3+level
}
function videoLimit(pred){return ownLimit(pred?.picks.map(([,p])=>100*p)||[])}
function assessRisk(k,r,rows){
 let risk=r?.surpriz_riski?{sinif:r.surpriz_riski,ps:r.surpriz_p,source:'10 dakika tahmini'}:r?.dailyRisk
 const official=!!risk
 const field=rows.filter(a=>!a.raw?.KOSMAZ&&a.finish?.[0]!=='Koşmaz')
 const legs=k?legsFor(k):r?.scope||[1,2]
 const leg=k?legs.find(i=>i===selectedLeg.get(day+k))||legs[0]:legs[0]
 const sources=[]
 if(leg){
  const snapshot=r.series?.filter(([t])=>t<data.plan?.[k.split('|')[0]]?.[k.split('|')[1]]&&(day<today()||day===today()&&t<=time())).at(-1)
  if(snapshot&&(!r.source||snapshot[0]>r.source))sources.push([field.map(a=>num(snapshot[1][a.ad]?.[leg-1])),leg+'. altılı AGF · '+snapshot[0]])
  sources.push([field.map(a=>num(a.raw?.['AGF'+leg])),leg+'. altılı AGF · '+(r.source||'eBayi')])
 }
 sources.push([field.map(a=>100*num(a.p_piyasa10)),'10 dk piyasa'])
 sources.push([field.map(a=>leg?morningReading(a,leg,legs,r).value:100*num(a.agf)),'Sabah AGF'])
 const source=sources.find(([v])=>preliminary(v))
 if(source)risk??=preliminary(...source)
 const pred=k&&field.length?raceVideo.predict(k,field,field.length):null
 const level=riskLevels.indexOf(risk?.sinif)
 return {risk,official,level,limit:level<0?0:level+3,field,pred}
}
function riskPanel(r,rows,assessment=assessRisk(null,r,rows)){
 const {risk,official,level:i}=assessment
 if(i<0)return '<small>Risk için veri bekleniyor</small></div>'
 const item=(label,v)=>Number.isFinite(num(v))?'<div>'+label+' · '+pct(v)+'</div>':''
 return '<button class="risk level'+i+'" aria-expanded="false" aria-controls="riskInfo">'+(official?'Risk':'Ön risk')+' · '+['Düşük','Orta','Yüksek'][i]+' ▾</button></div>'+
 '<div id="riskInfo" class="panel" hidden>'+esc((risk.source||'Günlük koşu modeli').replace(/^[12][.] altılı AGF/,'AGF'))+
 item('Favorinin payı',risk.favori)+item('Payı %10 altındaki atların toplamı',risk.ps)+
 item('Kazananın piyasa ilk 3 dışından gelme olasılığı',risk.p3)+
 (official?'':'<small>AGF dağılımına göre ön değerlendirme. Düşük paylı atların toplamı %19,8’i aşarsa orta, %31’i aşarsa yüksek.</small>')+'</div>'
}
document.addEventListener('click',e=>{
 const b=e.target.closest('.risk')
 if(!b)return
 const box=$('#riskInfo')
 box.hidden=!box.hidden
 b.setAttribute('aria-expanded',String(!box.hidden))
})
let formDB={}
function experimental(k){
 const c=data.cards[k]
 if(!c||!(new Date(c.olusturma_tr)<moment(k)))return null
 const list=c.ten||c.atlar?.map(a=>[a.ad,a.p_birlesik10])
 const codes=Object.fromEntries((c.atlar||[]).map(a=>[a.ad,a.raw?.KOD]))
 return formPick(formDB,day,list,codes)
}
function formPanel(k){
 const pick=experimental(k)
 if(!pick)return ''
 return '<section class="panel formPanel"><b class="gold">Form ve stil · Deneysel ilk 3</b><p>10 dk tahmini ve geçmiş sonuçlar</p>'+
 pick.values.slice(0,3).map(([n,p],i)=>'<div class="between"><span>'+(i+1)+'. '+esc(n)+'</span><b>'+pct(p)+'</b></div>').join('')+
 '<small>'+(pick.seen?pick.seen+' atta video bulgusu var. Tekrarlayan erken lider sayısı '+pick.leaders+'.':'Video bulgusu yok. Yalnızca form eklendi.')+' Yüzdeler model ağırlığıdır.</small></section>'
}
function positionReport(marks){
 if(!marks.length)return '<small>Yeterli yarış içi sıralama kaydı yok.</small>'
 const labels={'ön':'Erken lider','kaçak':'Kaçak adayı','atak':'Geç atak adayı','takip':'Takipçi adayı','belirsiz':'Stil belirsiz'}
 const recent=marks.filter(v=>v[3]).slice(0,3)
 return '<h3>Yarış içi hareketler</h3><small>'+marks.length+' kullanılabilir video · Son '+recent.length+' gözlem</small>'+
 recent.map(([d,s,j,track,result,pist,m])=>{
  const date=String(d).replace(/(....)(..)(..)/,'$3.$2.$1')
  const points=track.split(' ').map(item=>item.split('='))
  const path=points.map(([,v])=>v).filter((v,i,a)=>v!==a[i-1]).join(' → ')
  return '<div class="pick"><b class="gold">'+esc(labels[s])+'</b><small>'+date+' · '+esc(m)+' m '+esc(pist)+'<br>'+esc(j)+'</small><div>'+esc(path)+'</div><small>Video '+esc(points[0][0])+' – '+esc(points.at(-1)[0])+' · Sonuç '+esc(result||'—')+'</small></div>'
 }).join('')+'<small>Sıralar yaklaşık 4 saniyede bir örneklenir. Tekrarlar gizli. ? işareti okunamayan sırayı gösterir. Etiketler tahminidir.</small>'
}
function profile(a,r){
 const x=a.raw||{},s=a.sicil||{},d=a.distance||{},t=r.tip||{}
 const breed=t.irk||r.grup?.irk||r.programBreed,surface=t.pist||r.grup?.zemin,m=Number(t.mesafe)
 const line=(label,v)=>v!=null&&v!==''?'<div>'+label+' · '+esc(v)+'</div>':''
 const stats=v=>Array.isArray(v)?v.join(' / '):null
 let html='<div class="profile">'+raceVideo.profile(a)+'<h3>Yarış bilgileri</h3>'
 const f=formHistory(formDB,day,a.ad,x.KOD)
 if(f.starts){
  html+='<h3>2020’den itibaren yarış geçmişi</h3>'+line('Start',f.starts)+line('Galibiyet',f.wins+' · '+pct(f.wins/f.starts))+line('İlk 3',f.top+' · '+pct(f.top/f.starts))+line('Son '+f.count+' koşuda ilk 3',f.recent)
  html+='<small>Yarış gününden önceki kayıtlar · Arşiv sonu '+esc(formDB.last)+'</small>'
  html+=positionReport(f.marks)
  if(f.marks.length)html+='<h3>Video bulguları · Aday</h3>'+line('Erken liderlik',f.front)+line('Geç atak',f.late)+'<small>Örneklenen handikap görüntülerinden. Koşu stili kesinleşmedi.</small>'
 }
 html+=line('Kulvar',x.START??s.kulvar)+line('Antrenör',x.ANTRENORADI||s.antrenor)+line('Takı',x.TAKI||s.taki)+line('Son 6',x.SON6||s.son6)+line('Koşmadığı gün',x.KGS??s.kgs)+line('Son yarış jokeyi',s.onceki_jokey||s.son?.jokey)
 if(a.work)html+=line('Son idman',[a.work.tarih,a.work.tur,a.work.mesafe,a.work.sure,a.work.efor].filter(Boolean).join(' · '))
 if(s.son)html+=line('Son yarış',[s.son.tarih,s.son.hip,s.son.mesafe+' m',s.son.zemin,s.son.sira+'. sıra'].join(' · '))
 html+='<h3>Mesafe yorumu nasıl okunur?</h3><small>Soy satırları aynı soydan gelen atların sonuçlarına dayanır. Mesafe uygunluğu ise yalnızca bu atın hedefe ±200 m yakın yarışlarına bakar. Tüm pistler dahildir. En az 5 yarışta ilk üç oranı %40 ve üzeriyse uygun, %20 ile %40 arasındaysa orta, %20 altındaysa zayıf sayılır. Bu oran kazanma olasılığı değildir.</small>'
 const record=profiles.at?.[displayCode(a)],p=record?.[0]<day?record:null
 const bands=['kisa','orta','uzun']
 html+='<h3>Atın mesafe geçmişi</h3>'
 if(d.bugun||p||s.zemin_sicil?.[surface])html+='<small>Start / Galibiyet / İlk 3</small>'
 html+=line('Bu mesafe ±200 m',stats(d.bugun))+line(surface,stats(s.zemin_sicil?.[surface]))
 if(p){
  ;['Kısa · ≤1400 m','Orta · 1401–1799 m','Uzun · ≥1800 m'].forEach((label,i)=>{
   html+='<div class="between"><span>'+label+'</span><b>'+esc(stats(p.slice(2+i*3,5+i*3)))+'</b></div>'
  })
  html+='<small>Son kayıt · '+esc(p[0])+'</small>'
 }
 const rows=bands.map((b,i)=>{
  const z=profiles.segment?.[[breed,surface,b].join('|')]
  if(!z)return ''
  const active=m>0&&i===(m<=1400?0:m<=1900?1:2)
  return '<div class="between '+(active?'mint':'')+'"><span>'+['≤1400','1401–1900','>1900'][i]+' m · '+esc(z[0])+' koşu</span><b>'+price(z[1])+'</b></div>'
 }).join('')
 if(rows)html+='<h3>'+esc(breed)+' · '+esc(surface)+'</h3><small>Favorilerin kazanma oranı</small>'+rows
 return html+'</div>'
}

let latestModel=null,modelOnline=false,modelChecked=""
try{latestModel=JSON.parse(localStorage.getItem('model9')||'null')}catch{}
function modelDate(iso){
 return new Date(iso).toLocaleString('tr-TR',{...tz,day:'numeric',month:'short',hour:'2-digit',minute:'2-digit'})
}
function acceptModel(m){
 modelOnline=!!(m?.cards&&m.through<m.day&&Number.isFinite(Date.parse(m.trained))&&Number.isInteger(m.races))
 if(!modelOnline)return
 if(latestModel&&(m.day<latestModel.day||Date.parse(m.trained)<Date.parse(latestModel.trained))){
  modelOnline=false
  return
 }
 latestModel=m
 modelChecked=time()
 try{localStorage.setItem('model9',JSON.stringify(m))}catch{notify('Model telefona kaydedilemedi.')}
}
function modelStatus(){
 const m=latestModel
 if(!m)return '<small>Model güncellemesi bekleniyor</small>'
 const date=m.through.split('-').reverse().join('.')
 return '<div class="modelInfo"><b>Son eğitim · '+esc(modelDate(m.trained))+'</b><br>'+
 '<small>'+esc(date)+' dahil · '+m.races.toLocaleString('tr-TR')+' koşu<br>'+
 (!modelOnline?'Çevrimdışı kayıt · Son kontrol başarısız':m.day!==today()?'Bugünün model tahminleri bekleniyor':'Model kontrolü · '+modelChecked)+'</small></div>'
}
function archivePick(k){
 const m=latestModel, card=data.cards[k],item=m?.cards?.[k]
 if(!item||m.day!==day||m.through>=day||!card?.atlar?.length||!item.p||!Array.isArray(item.special))return null
 const start=moment(k)
 if(!(new Date(item.at)<start&&Date.parse(item.at)>=Date.parse(m.trained))||item.start!==data.plan[k.split('|')[0]][k.split('|')[1]])return null
 const names=card.atlar.map(a=>a.ad)
 if(names.length!==Object.keys(item.p).length||new Set(names).size!==names.length||
    !names.every(n=>Number.isFinite(item.p[n])&&item.p[n]>=0)||Math.abs(names.reduce((s,n)=>s+item.p[n],0)-1)>.001)return null
 if(card.atlar.some(a=>a.raw?.JOKEYADI&&item.riders?.[a.ad]&&a.raw.JOKEYADI!==item.riders[a.ad]))return null
 let values=names.map(n=>[n,item.p[n]]),label='Arşiv adayı'
 const ten=card.ten||card.atlar.map(a=>[a.ad,a.p_birlesik10])
 const scores=new Map(ten),sum=ten.reduce((s,t)=>s+t[1],0)
 if(new Date(card.olusturma_tr)<start&&scores.size===names.length&&sum>0&&names.every(n=>Number.isFinite(scores.get(n))&&scores.get(n)>=0)){
  values=values.map(([n,p])=>[n,.8*scores.get(n)/sum+.2*p])
  label='Karma aday'
 }
 values.sort((a,b)=>b[1]-a[1])
 const extra=item.special.find(n=>values.slice(3).some(v=>v[0]===n))
 return {values,label,extra,at:item.at}
}
function candidatePanel(k){
 const p=archivePick(k)
 if(!p)return ''
 const rows=p.values.slice(0,3).map(([n,v],i)=>'<div class="between"><span>'+(i+1)+'. '+esc(n)+'</span><b>'+pct(v)+'</b></div>').join('')
 return '<section class="panel candidate"><b class="mint">'+p.label+' · İlk 3</b>'+rows+
 (p.extra?'<div class="gold">Sürpriz adayı · '+esc(p.extra)+'</div>':'')+
 '<small>Arşiv tahmini · '+esc(modelDate(p.at))+(p.label==='Karma aday'?' · %80 son 10 dk, %20 arşiv':'')+
 (modelOnline?'':' · Kayıtlı')+'</small></section>'
}

let waiting=false,returnPage='program'
const hasRaces=plan=>Object.values(plan||{}).some(r=>r&&Object.keys(r).length)
function showDay(d,record){
 if(day!==d){race='';hip='';marketId++}
 day=d
 data=record||{}
 $('#date').value=d
 $('#dateText').textContent=new Date(d+'T12:00:00+03:00').toLocaleDateString('tr-TR',{...tz,day:'numeric',month:'short',year:'numeric'})
 pickHip()
}
async function load(){
 raceVideo.update()
 const id=++loading
 let d=waiting?today():day
 const saved=JSON.parse(localStorage.getItem('recent8')||'null')
 const record=date=>saved?.day===date?saved.data:archive[date]
 const previous=new Date(Date.parse(d+'T12:00:00Z')-86400000).toISOString().slice(0,10)
 if(d===today()&&!hasRaces(record(d)?.plan)){
  if(!waiting){returnPage=page}
  if(!waiting&&hasRaces(record(previous)?.plan))page='report'
  waiting=true
  if(day!==previous||!data.plan){
   if(hasRaces(record(previous)?.plan))showDay(previous,record(previous))
   else showDay(d,{})
  }
 }else showDay(d,record(d))
 render();updateStatus('Kontrol ediliyor…')
 let [plan,model]=await Promise.all([get('plan/'+d+'.json'),get(url+'mobil/guncel.json?t='+Date.now(),true)])
 if(id!==loading)return
 if(waiting){
  if(!hasRaces(plan?.kosular)&&!hasRaces(record(d)?.plan)){
   const prior=data.plan?{kosular:data.plan}:await get('plan/'+previous+'.json')
   if(id!==loading)return
   if(!hasRaces(prior?.kosular)){
    render();updateStatus('Program bekleniyor')
    return
   }
   if(!data.plan){page='report';showDay(previous,{})}
   d=previous;plan=prior
  }else{
   waiting=false;page=returnPage;showDay(d,record(d))
  }
 }
 acceptModel(model)
 if(!hasRaces(plan?.kosular)&&android&&d===today()&&data.plan)plan={kosular:data.plan,offline:true}
 if(!hasRaces(plan?.kosular)){
  render();updateStatus(data.checked?'Kayıtlı · '+data.checked:data.program?'eBayi · Kayıtlı program':data.plan?'Cihazdaki arşiv':'Veri alınamadı')
  return
 }
 const cities=Object.keys(plan.kosular)
 const families=get('soy_kayit.json')
 const independent=Promise.all(cities.map(h=>get('tahminler/'+d+'_'+h+'_agfsiz.json')))
 const am=Promise.all(cities.map(h=>get('agf_kayit/'+d+'/TAM_'+h+'_ebayi.json')))
 const workouts=Promise.all(cities.map(h=>get('galop/'+d+'_'+h+'.json')))
 const results=Promise.all(cities.map(h=>android&&d===today()&&Object.values(plan.kosular[h]).some(t=>t<time())?programFor(h,d,'results'):null))
 const official=Promise.all(cities.map(h=>android&&d<=today()&&Object.values(plan.kosular[h]).some(t=>d<today()||t<=time())?programFor(h,d,'official'):null))
 const programs=cities.map(h=>android&&d===today()?programFor(h,d):null)
 const [early,live,times,finish,info,distances,risks,openingData,...cards]=await Promise.all(['tahminler_10dk/'+d+'.json','ogrenme/canli/'+d+'.json','agf_kayit/'+d+'/ilk_zaman.json','denetim/sonuc/'+d+'.json','hipodrom_sicil/'+d+'_analiz.json','hipodrom_sicil/'+d+'_mesafe.json','kosu_riski/'+d+'.json','agf_kayit/'+d+'/ara.json',...cities.map(h=>'tahminler/'+d+'_'+h+'.json')].map(s=>get(s)))
 if(id!==loading)return
 const raw=await Promise.all(programs),training=await workouts,baseline=await am,posted=await results,officialData=await official,earlyCards=await independent,freshFamily=await families
 if(id!==loading)return
 if(freshFamily&&typeof freshFamily==='object'){
  profiles.family??={}
  for(const [name,row] of Object.entries(freshFamily)){
   if(row?.baba&&row.anne&&row.anne_babasi)profiles.family[name]={...row,code:profiles.ids?.[name]}
  }
 }
 const old=data
 const combined={...profiles.verified?.[d],...old.finish,...Object.assign({},...cities.map((h,i)=>resultsFor(posted[i],h,d,plan.kosular[h]))),...finish}
 if(d===today()&&old.checked){
  for(const h of cities)if(times?.[h]?.tjk&&!old.times?.[h]?.tjk)notify(h+' ilk AGF kaydı geldi.')
 }
 data={...old,extra:openingData?.kosular||old.extra,plan:plan.kosular,checked:time(),times:times||old.times||{},finish:combined,cards:{...old.cards},morning:{...old.morning},live:{...old.live},errors:Object.keys(plan.hatalar||{}).length}
 for(const [i,h] of cities.entries()){
  if(cards[i])data.morning[h]=cards[i]
  if(cards[i]&&!old.morning?.[h]&&d===today())notify(h+' sabah tahmini kaydedildi.')
  for(const no of Object.keys(data.plan[h])){
   const k=h+'|'+no, r=early?.kosular?.[k], x=info?.[h]?.[no]
   const card=data.cards[k]||{}
   const draft=data.morning[h]?.find(y=>y.kosu==no)
   const independentRace=earlyCards[i]?.find?.(y=>y.kosu==no)
   const rows=r?.atlar||draft?.atlar||independentRace?.atlar||card.atlar||[]
   const programBreed=['Arap','İngiliz'].find(b=>[draft?.baslik,independentRace?.baslik].some(t=>t?.includes(b)))
   data.cards[k]={...card,...r,programBreed:programBreed||card.programBreed,independent:independentRace?.atlar||card.independent,ten:r?.atlar?.map(a=>[a.ad,a.p_birlesik10])||card.ten,am:card.am||baseline[i]?.[no],dailyRisk:risks?.[k]||card.dailyRisk,grup:x?.grup||card.grup,atlar:rows.map(a=>{
    const t=x?.atlar?.[a.ad]||{},prev=card.atlar?.find(b=>a.ad===b.ad)
    return {...prev,workouts:training[i]?.[a.ad]?.idmanlar||prev?.workouts,work:training[i]?.[a.ad]?.idmanlar?.[0]||prev?.work,sicil:x?.atlar?.[a.ad]||prev?.sicil,distance:distances?.[h]?.[a.ad]||prev?.distance,ad:a.ad,no:a.no||prev?.no,p_birlesik10:a.p_birlesik10??prev?.p_birlesik10,p_piyasa10:a.p_piyasa10??prev?.p_piyasa10,jokey:t.jokey||prev?.jokey,kilo:t.kilo??prev?.kilo,hp:t.hp??prev?.hp}
   })}
   data.cards[k]=mergeProgram(data.cards[k],raw[i],no)
   data.cards[k].series=sampleSeries(k)
   freezeAgf(k)
   const l=live?.[k]
   if(l)data.live[k]={names:Object.keys(l.rows),p:l.p.aktif,created:l.created,arm:l.calibration?.enabled?'A kalibre':l.active?.arm||'A'}
  }
 }
 for(const [i,h] of cities.entries()){
  const verified=officialResults(officialData[i]?.csv,h,d,data.plan[h],data.cards)
  for(const [k,f] of Object.entries(verified)){
   if(!Object.values(combined[k]||{}).some(v=>Number(v?.[0])===1))combined[k]=f
  }
 }
 cache();pickHip();render();updateStatus(waiting?'Program bekleniyor':plan.offline?'Kayıtlı plan':'Plan kontrolü · '+data.checked)
}
function keys(){return Object.keys(data.plan?.[hip]||{}).map(n=>hip+'|'+n)}
const moment=k=>new Date(day+'T'+data.plan[k.split('|')[0]][k.split('|')[1]]+':00+03:00')
const stamp=s=>s?String((Number(s.slice(0,2))+3)%24).padStart(2,'0')+':'+s.slice(2,4):'—'
const btn=(a,value,text,on=false)=>'<button data-do="'+a+'" data-value="'+esc(value)+'" class="'+(on?'on':'')+'">'+text+'</button>'
const panel=msg=>'<div class="panel"><p>'+msg+'</p></div>'
function row(k){
 const [h,n]=k.split('|'),r=data.cards[k]||{},finish=data.finish?.[k],t=data.plan[h][n],g=r.grup||{}
 const line=[r.tip?.tur||g.tur,(g.mesafe||r.tip?.mesafe)?(g.mesafe||r.tip.mesafe)+' m':'',g.zemin||r.tip?.pist].filter(x=>x&&x!=='?').join(' · ')
 const winners=Object.keys(finish||{}).filter(name=>Number(finish[name]?.[0])===1)
 const text=finish?'Sonuç':data.live?.[k]?'5 dk':r.olusturma_tr?'10 dk':r.atlar?.length?r.atlar.length+' at':'Bekliyor'
 return '<button class="row" data-do="race" data-value="'+esc(k)+'"><span class="time">'+esc(t)+'</span><div><b>'+esc(n)+'. Koşu</b><small>'+esc(line||h)+'</small>'+(winners.length?'<small class="mint">Kazanan · '+esc(winners.join(' / '))+'</small>':'')+'</div><span class="badge">'+text+'</span>'+icon('next')+'</button>'
}
function clock(){
 const el=$('#counter');if(!el)return
 const left=Math.ceil((new Date(el.dataset.at)-Date.now())/1000)
 if(left<=0){el.textContent='Planlanan saat geçti';return}
 el.textContent=[Math.floor(left/3600),Math.floor(left%3600/60),left%60].map(x=>String(x).padStart(2,'0')).join(':')
}
function home(){
 const list=keys(),n=list.find(k=>moment(k)>new Date()),times=data.times[hip]||{}
 const next=n?esc(n.split('|')[1])+'. Koşu · '+esc(data.plan[hip][n.split('|')[1]]):esc(hip)+' · '+list.length+' koşu'
 const tag=n?'<span id="counter" data-at="'+moment(n).toISOString()+'"></span> kaldı':Object.keys(data.finish).filter(k=>k.startsWith(hip+'|')).length+' sonuç kaydı'
 const frozen=!!data.morning[hip]?.length
 const agf=times.tjk_tam?'TJK kayıt eşiği · '+stamp(times.tjk_tam):times.tjk?'İlk AGF · '+stamp(times.tjk):'TJK kaydı bekleniyor'
 const hero='<section class="hero"><div class="eyebrow">'+(n?'SIRADAKİ START':'GÜNÜN ÖZETİ')+'</div><h2>'+next+'</h2><p>'+tag+'</p><span class="pill">'+agf+'</span>'+(n?coverage(data.cards[n]):'')+'</section>'
 const market=page==='market'?'<div class="panel"><h3>İlk yayın · TSİ</h3><div class="between"><span>TJK '+stamp(times.tjk)+'</span><span>eBayi '+stamp(times.ebayi)+'</span></div><p>Tüm koşular için AGF takibi '+clock16(opening(hip))+' itibarıyla başlar. Koşuya dokunarak tüm atları gör.</p></div>':''
 return hero+modelStatus()+market+'<div class="between"><h2>'+list.length+' koşu</h2><small>'+(frozen?'Sabah tahmini sabitlendi':'Sabah tahmini bekleniyor')+'</small></div>'+list.map(row).join('')
}
function horses(k){
 const r=data.cards[k]||{},l=data.live?.[k],m=data.morning[k.split('|')[0]]?.find(x=>x.kosu==k.split('|')[1])
 const runners=r.atlar||m?.atlar||[]
 const field=runners.filter(a=>!a.raw?.KOSMAZ&&data.finish?.[k]?.[a.ad]?.[0]!=='Koşmaz')
 const valid=list=>field.length&&field.every(a=>num(list?.find(b=>b.ad===a.ad)?.p)>0)
 const independent=valid(r.independent)?r.independent:m?.agf_yok&&valid(m.atlar)?m.atlar:null
 const base=!m?.agf_yok&&valid(m?.atlar)?m.atlar:null
 function weights(list){
  const w=new Map((list||[]).map(a=>[a.ad,num(a.p)]))
  const sum=field.reduce((v,a)=>v+(w.get(a.ad)||0),0)
  return name=>sum>0?w.get(name)/sum:NaN
 }
 const marketP=weights(base),independentP=weights(independent)
 return runners.map(x=>{
  const z=m?.atlar.find(a=>a.ad===x.ad)
  return {...x,no:x.no||z?.no,morningP:marketP(x.ad),independentP:independentP(x.ad),prob:l?l.p[l.names.indexOf(x.ad)]:x.p_birlesik10??z?.p,agf:m?.agf_yok?null:z?.agf,finish:data.finish[k]?.[x.ad]}
 }).sort((a,b)=>(b.prob??0)-(a.prob??0))
}
function freezeAgf(k){
 const [h,no]=k.split('|'),c=data.cards[k],t=opening(h)
 const before=/^\d\d:\d\d$/.test(c.source)&&minutes16(c.source)<t
 const morning=data.morning?.[h]?.find(x=>x.kosu==no)
 const legs=legsFor(k)
 c.fixedAgf??={}
 for(const i of legs){
  const fixed=c.fixedAgf[i]??={}
  function save(slot,entries){
   if(fixed[slot]||!entries.length||!entries.every(([,v])=>Number.isFinite(v)&&v>=0)||!entries.some(([,v])=>v>0))return
   fixed[slot]=Object.fromEntries(entries.map(([name,v,r])=>[name,[v,r>0?r:1+entries.filter(([,x])=>x>v).length]]))
  }
  const fromFile=src=>Object.entries(src||{}).filter(([,v])=>!v[3]).map(([n,v])=>[n,num(v[i-1])])
  const live=()=>(c.atlar||[]).map(a=>[a.ad,num(a.raw?.['AGF'+i]),num(a.raw?.['AGFSIRA'+i])])
  save('am',fromFile(c.am))
  if(i===legs[0]&&!morning?.agf_yok)save('am',(morning?.atlar||[]).map(a=>[a.ad,100*num(a.agf)]))
  if(before)save('am',live())

 }
 return legs
}
function morningReading(a,i,legs,card){
 const official=i===legs[0]&&Number.isFinite(num(a.agf))
 const value=official?100*num(a.agf):num(card.fixedAgf?.[i]?.am?.[a.ad]?.[0]??card.am?.[a.ad]?.[i-1])
 return {value,label:official||!Number.isFinite(value)?'Resmî sabah AGF':'Sabah AGF (eBayi)'}
}
function agfPosition(name,legs,fixed,rows){
 const runner=rows.find(a=>a.ad===name)
 const order=(v,values)=>Number.isFinite(v)&&values.every(Number.isFinite)?1+values.filter(x=>x>v).length:null
 const lines=[]
 for(const slot of ['current','am','model']){
  if(slot==='model'){
   const p=runner?.morningP,r=order(p,rows.map(a=>a.morningP))
   lines.push('<span class="modelAM">Sistem AGF'+(r?' '+r+'. sıra':'')+' · '+pct(p)+'</span>')
   continue
  }
  for(const i of legs.slice(0,1)){
   const am=morningReading(runner,i,legs,{fixedAgf:fixed})
   const label=slot==='am'?am.label:'Resmî güncel AGF'
   const rank=order(am.value,rows.map(a=>morningReading(a,i,legs,{fixedAgf:fixed}).value))
   let pair=Number.isFinite(am.value)?[am.value,rank]:null
   if(slot==='current'){
    const raw=rows.find(a=>a.ad===name)?.raw
    const v=num(raw?.['AGF'+i]),official=num(raw?.['AGFSIRA'+i])
    const values=rows.map(a=>num(a.raw?.['AGF'+i]))
    const complete=values.every(x=>Number.isFinite(x)&&x>=0)&&values.some(x=>x>0)
    const rank=Number.isInteger(official)&&official>0?official:complete?1+values.filter(x=>x>v).length:null
    pair=Number.isFinite(v)&&rank?[v,rank]:null
   }
   lines.push(label+(pair?(pair[1]?' '+pair[1]+'. sıra':'')+' · '+price(pair[0]):' · Kayıt bekleniyor'))
  }
 }
 return lines.join('<br>')
}
function podium(k){
 const places=Object.entries(data.finish?.[k]||{})
  .map(([name,result])=>[name,Number(result?.[0])])
  .filter(([,rank])=>Number.isInteger(rank)&&rank>=1&&rank<=3)
  .sort((a,b)=>a[1]-b[1])
 if(!places.length)return ''
 const numbers=new Map(horses(k).map(a=>[a.ad,a.no??a.raw?.NO]))
 return '<section class="panel podium" aria-label="Koşu sonucu">'+places.map(([name,rank])=>{
  const no=numbers.get(name)
  return '<div class="place"><b>'+rank+'.</b><span>'+(no?'<strong class="gold">'+esc(no)+'</strong> ':'')+esc(name)+'</span></div>'
 }).join('')+'</section>'
}
function rankHeading(k,r){
 const [city,no]=k.split('|')
 const starts=(data.morning?.[city]||[]).filter(x=>x.coklu_ganyan_baslar?.includes(6)).map(x=>+x.kosu).sort((a,b)=>a-b)
 const prev=data.cards[city+'|'+(+no-1)]?.scope
 const inferred=r?.scope?.find(i=>+no===1||Array.isArray(prev)&&!prev.includes(i))
 const start=r?.altiliStart||(starts.length?starts.indexOf(+no)+1:inferred)
 const marker=start===1||start===2?'<p class="gold">'+start+'. Altılı Başlangıç</p>':''
 return marker+(r?.scope?.length===0?'<p>AGF yok</p>':r?.source?'<p>eBayi · '+esc(r.source)+'</p>':'')
}
function ranking(k){
 const rows=horses(k),r=data.cards[k],live=data.live?.[k]
 if(!rows.length)return panel('At listesi henüz alınamadı.')
 const src=live?'Canlı · Son 5 dk · '+esc(live.arm):r?.olusturma_tr?'10 dk tahmini':data.morning[hip]?.length?'Sabah tahmini':'Program · Tahmin bekleniyor'
 const fixedLegs=r?freezeAgf(k):[]
 const assessment=assessRisk(k,r,rows)
 return candidatePanel(k)+raceVideo.panel(k,assessment.field,videoLimit(assessment.pred),assessment.pred)+formPanel(k)+'<div class="between"><h3>'+src+'</h3>'+riskPanel(r,rows,assessment)+rankHeading(k,r)+'<p>Ayrıntılar için at adına dokun.</p>'+rows.map((a,i)=>{
  const p=num(a.raw?.['AGF'+fixedLegs[0]]),result=a.finish?.[0]
  const rates=agfPosition(a.ad,fixedLegs,r?.fixedAgf,rows)
  return '<details data-name="'+esc(a.ad)+'"><summary><div class="rowHead between"><span class="gold">'+esc(a.no||'•')+'</span><span class="horse">'+esc(a.ad)+'</span></div><small>'+esc(a.jokey||'Jokey bilgisi yok')+(result?' · '+(typeof result==='number'?result+'. sıra':esc(result)):'')+'</small>'+rider(a)+(rates?'<strong class="mint">'+rates+'</strong>':'')+(Number.isFinite(p)?'<div class="bar"><i style="width:'+Math.max(0,Math.min(100,p))+'%"></i></div>':'')+pedigree(a,r)+'</summary><p>Kilo '+esc(a.kilo)+' kg · HP '+esc(a.hp)+'<br>10 dk piyasa '+pct(a.p_piyasa10)+'<br>Kesin ganyan '+esc(a.finish?.[1])+'</p>'+profile(a,r)+'</details>'
 }).join('')
}
function graph(points){
 if(points.length<2)return ''
 const high=Math.max(...points),low=Math.min(...points)
 const coords=points.map((v,i)=>[4+292*i/(points.length-1),high===low?35:63-54*(v-low)/(high-low)].join(',')).join(' ')
 return '<svg class="chart" viewBox="0 0 300 70" preserveAspectRatio="none" aria-label="Ölçüm sırasına göre eğilim"><path d="M0 65H300M0 35H300M0 5H300" stroke="#314358"/><polyline points="'+coords+'" stroke="#59debb" fill="none" stroke-width="2.5"/></svg>'
}
let metric=0,marketMsg=''
const agfMinutes=[60,30,10]
const checkpoints=[...agfMinutes,5,1]
const minutes16=s=>Number(s.slice(0,2))*60+Number(s.slice(3,5))
const clock16=n=>String(Math.floor(n/60)).padStart(2,'0')+':'+String(n%60).padStart(2,'0')
function opening(h,plan=data.plan){
 return Math.min(...Object.values(plan[h]).map(minutes16))-60
}
function due16(h,now){
 const first=opening(h)
 return now>=first&&Object.values(data.plan[h]).some(s=>minutes16(s)>now&&
   (now===first||checkpoints.includes(minutes16(s)-now)))
}
function applyMeeting(h,raw){
 for(const [no,start] of Object.entries(data.plan[h])){
  const k=h+'|'+no,card=data.cards[k]
  if(!card||raw.checked>=start||(/^\d\d:/.test(card.source)&&raw.checked<card.source))continue
  data.cards[k]=mergeProgram(card,raw,no)
  data.cards[k].series=sampleSeries(k)
  freezeAgf(k)
 }
}
const fetching16=new Set()
function tick16(){
 if(!android||!ready||document.hidden||day!==today()||!data.plan)return
 const now=minutes16(time()),d=day
 for(const h of Object.keys(data.plan)){
  const token=d+h+now
  if(!due16(h,now)||fetching16.has(token))continue
  fetching16.add(token)
  programFor(h,d).then(raw=>{
   if(!raw?.kosular?.length){fetching16.delete(token);return}
   if(d!==day||!data.plan?.[h])return
   applyMeeting(h,raw)
   cache()
   if(!race||race.startsWith(h+'|')){
    const opened=[...document.querySelectorAll('details[open]')].map(el=>el.dataset.name)
    const y=scrollY
    render()
    document.querySelectorAll('details').forEach(el=>el.open=opened.includes(el.dataset.name))
    scrollTo(0,y)
   }
  })
 }
}
setInterval(tick16,10000)
let videoMinute=''
setInterval(()=>{
 if(!ready||document.hidden||!data.plan||day!==today()||videoMinute===day+time())return
 videoMinute=day+time()
 if(Object.keys(data.cards||{}).some(k=>Math.ceil((moment(k)-Date.now())/60000)===60)){
  const y=scrollY
  render()
  scrollTo(0,y)
 }
},10000)

function legsFor(k){
 const c=data.cards[k]||{},no=Number(k.split('|')[1])
 if(c.scope)return c.scope
 const starts=(data.morning[k.split('|')[0]]||[]).filter(r=>r.coklu_ganyan_baslar?.includes(6)).map(r=>Number(r.kosu)).sort((a,b)=>a-b)
 if(starts.length)return starts.map((start,i)=>no>=start&&no<start+6?i+1:0).filter(Boolean)
 return [1,2].filter(i=>c.atlar?.some(a=>Number.isFinite(num(a.raw?.['AGF'+i])))||
  c.series?.some(s=>Object.values(s[1]).some(v=>Number.isFinite(num(v[i-1])))))
}
function sampleSeries(k){
 const c=data.cards[k]||{},samples=new Map(c.series||[])
 if(/^\d\d:\d\d$/.test(c.source)&&minutes16(c.source)>=opening(k.split('|')[0])&&c.source<data.plan[k.split('|')[0]][k.split('|')[1]]&&c.atlar?.some(a=>a.raw)){
  const values={...samples.get(c.source)}
  for(const a of c.atlar){
   const old=values[a.ad]||[]
   values[a.ad]=[a.raw?.AGF1??old[0],a.raw?.AGF2??old[1],old[2],old[3]]
  }
  samples.set(c.source,values)
 }
 return [...samples].sort(([a],[b])=>a.localeCompare(b))
}
function deltaText(v){
 if(!Number.isFinite(v))return 'Karşılaştırma bekleniyor'
 const n=Math.round(v*100)
 return '<b class="'+(n>0?'level0':n<0?'level2':'')+'">'+(n>0?'+':'')+(n/100).toFixed(2).replace('.',',')+' puan</b>'
}
function trends(k,legs,series){
 const [h,no]=k.split('|'),first=opening(h),start=minutes16(data.plan[h][no])
 const now=day===today()?minutes16(time()):day<today()?1440:-1
 const leg=legs.includes(metric+1)?metric+1:legs[0],idx=leg-1,c=data.cards[k]||{}
 const line=(label,value)=>'<div class="between"><span>'+esc(label)+'</span><strong>'+value+'</strong></div>'
 const cards=horses(k).map(a=>{
  const frozen=leg===legs[0]&&Number.isFinite(num(a.agf))
  const base=morningReading(a,leg,legs,c).value
  const pts=series.map(([clock,values])=>{
   const v=values[a.ad],t=minutes16(clock)
   return {clock,t,value:v?.[3]?NaN:num(v?.[idx])}
  }).filter(p=>Number.isFinite(p.value)&&p.t>=first&&p.t<start&&p.t<=now)
  const last=pts.at(-1),previous=last&&pts.find(p=>p.t<last.t&&last.t-p.t<=10)
  const rise=last&&start-last.t<=10&&previous&&last.value-previous.value>=2
  let html='<div class="panel change quote"><h3>'+esc(a.ad)+'</h3>'
  html+=line(frozen?'Sabah AGF · Dondurulan':c.am?'Sabah AGF · eBayi TAM':'Sabah AGF',price(base))
  if(!last&&c.source==='Paket kaydı')html+=line('Saati bilinmeyen kayıt',price(a.raw?.['AGF'+leg]))
  const targets=new Map([[first,'İlk koşuya 60 dk']])
  for(const m of agfMinutes)if(start-m!==first)targets.set(start-m,m+' dk')
  const lines=new Map()
  for(const [target,label] of targets){
   const timed=target===start-30||target===start-10
   if(timed&&target>now)continue
   const p=timed?pts.find(p=>p.t===target):pts.filter(p=>p.t<=target&&target-p.t<=30).at(-1)
   lines.set(target,{label:p&&p.t!==target?label+' (ölçüm '+p.clock+')':label,value:p?.value})
  }
  if(pts.length)html+=graph(pts.map(p=>p.value))
  const latestTarget=[...lines.keys()].filter(t=>Number.isFinite(lines.get(t).value)).at(-1)
  for(const [t,{label,value}] of [...lines].sort(([a],[b])=>a-b)){
   const text=Number.isFinite(value)?price(value):t>=now?'Bekleniyor':'Kayıt yok'
   html+=line(label+' · '+clock16(t),latestTarget===t?'<span class="mint">'+text+'</span>':text)
  }
  if(last)html+='<hr>'+line('Sabaha göre',deltaText(last.value-base))
  if(rise)html+='<p class="level0">Hızlı AGF artışı · '+previous.clock+' → '+last.clock+' · '+deltaText(last.value-previous.value)+'</p>'
  return html+'</div>'
 }).join('')
 return '<p>'+esc(h)+' · Tüm koşularda takip '+clock16(first)+' itibarıyla</p><small>Türkiye saati · Son dolu zaman satırı yeşil. Grafik ölçüm sırasını gösterir.</small>'+cards
}
function market(k){
 const series=sampleSeries(k),legs=legsFor(k)
 if(metric!==2&&!legs.includes(metric+1))metric=legs.length?legs[0]-1:2
 const choose='<div class="tabs">'+['1. altılı','2. altılı','Ganyan'].map((s,i)=>i===2||legs.includes(i+1)?btn('metric',i,s,i===metric):'').join('')+'</div>'
 const guide='<p>'+(metric<2?'AGF '+(metric+1)+' · '+(metric+1)+'. altılıda bu ata verilen oyların yüzdesi.':'Ganyan · At kazanırsa 1 TL için tahmini brüt ödeme.')+'</p>'
 if(metric<2)return choose+trends(k,legs,series)
 const names=[...new Set(series.flatMap(s=>Object.keys(s[1])))]
 const seriesFor=name=>series.filter(s=>s[1][name]&&!s[1][name][3]&&Number.isFinite(num(s[1][name][metric]))&&(metric<2||(num(s[1][name][metric])>0&&num(s[1][name][metric])!==999.99))).map(s=>[s[0],num(s[1][name][metric])])
 const items=names.map(name=>[name,seriesFor(name)]).filter(a=>a[1].length)
 const format=v=>v.toFixed(2).replace('.',',')
 const value=v=>metric<2?price(v):format(v)+' TL'
 return choose+guide+(marketMsg?'<small>'+esc(marketMsg)+'</small>':'')+(items.length?'<p>eBayi · Ölçüm sırası · Türkiye saati</p>'+items.map(([name,pts])=>{
  const first=pts[0],last=pts[pts.length-1]
  const reading=(label,p)=>'<div><small>'+label+' · '+esc(p[0])+'</small><strong>'+value(p[1])+'</strong></div>'
  const start='<div class="panel quote"><div class="between"><b>'+esc(name)+'</b><small>'+pts.length+' ölçüm</small></div>'
  if(pts.length===1)return start+reading('Tek kayıt',first)+'</div>'
  const delta=Math.round(last[1]*100)-Math.round(first[1]*100)
  const change=delta===0?'Değişmedi':(delta>0?'↑ ':'↓ ')+format(Math.abs(delta)/100)+(metric<2?' puan':' TL')+(delta>0?' arttı':' düştü')
  return start+'<div class="readings">'+reading('İlk',first)+reading('Son',last)+'</div>'+graph(pts.map(p=>p[1]))+'<b class="'+(delta>0?'mint':delta<0?'gold':'')+'">'+change+'</b></div>'
 }).join(''):panel('Bu ölçüm için henüz kayıt yok.'))
}
async function prices(plotKey,force=false){
 const id=++marketId,k=plotKey||race,d=day,[h,no]=k.split('|'),card=data.cards?.[k]
 const stale=()=>id!==marketId||d!==day||card!==data.cards?.[k]||(plotKey?page!=='report'||race:race!==k||(!force&&tab==='rank'))
 if(!card||!force&&!plotKey&&card.series?.length&&d<today()&&archive[d]?.cards?.[k]?.series?.length)return
 if(plotKey)notify('Piyasa kayıtları aranıyor…')
 marketMsg='Ölçümler aranıyor…';render()
 const files=await get('https://api.github.com/repos/'+repo+'/contents/veri/agf_kayit/'+d+'?ref='+branch,true)
 if(stale())return
 let list=(Array.isArray(files)?files:[]).map(f=>f.name).filter(n=>n.startsWith(h+'_')&&/_\d{4}UTC_ebayi\.json$/.test(n)).map(name=>{
  const clock=stamp(name.split('_')[1])
  return {name,clock,mins:(moment(k)-new Date(d+'T'+clock+':00+03:00'))/60000}
 }).filter(a=>a.mins>0&&minutes16(a.clock)>=opening(h)&&(d<today()||a.clock<=time())).sort((a,b)=>b.mins-a.mins)
 const selected=new Set(list.slice(-14))
 if(list.length)selected.add(list[0])
 for(const a of list)if(a.mins<=60)selected.add(a)
 for(const m of checkpoints){
  const hit=list.find(a=>a.mins===m)
  if(hit)selected.add(hit)
 }
 list=list.filter(a=>selected.has(a))
 const series=[]
 for(let i=0;i<list.length;i+=4){
  if(stale())return
  const group=list.slice(i,i+4)
  const res=await Promise.all(group.map(a=>get('agf_kayit/'+d+'/'+a.name)))
  res.forEach((r,j)=>{if(r?.[no])series.push([group[j].clock,r[no]])})
 }
 if(stale())return
 if(series.length){
  const all=new Map(series)
  for(const [clock,map] of sampleSeries(k)){
   const combined={...all.get(clock)}
   for(const [n,v] of Object.entries(map)){
    const old=combined[n]||[]
    combined[n]=[v[0]??old[0],v[1]??old[1],v[2]??old[2],v[3]??old[3]]
   }
   all.set(clock,combined)
  }
  card.series=[...all];cache()
 }
 if(plotKey){
  notify(series.length?'Piyasa kayıtları güncellendi.':'Yeni ölçüm alınamadı.')
  const plot=[...document.querySelectorAll('.racePlot')].find(el=>el.dataset.key===k)
  if(plot)setPlot(plot,{})
  return
 }
 marketMsg=!Array.isArray(files)?'GitHub ölçümleri alınamadı.':series.length?'Son kayıt · '+series[series.length-1][0]:'Piyasa kaydı bekleniyor.'
 render()
}
function raceInfo(r={}){
 const t=r.tip||{},g=r.grup||{},c=r.conditions||{},w=r.weather||{}
 const valid=x=>x&&x!=='?'&&x!=='False'
 const surface=valid(t.pist)?t.pist:g.zemin
 const meters=num(t.mesafe)||num(g.mesafe)
 const kind=valid(t.tur)?t.tur:g.tur
 const title=[kind,meters>0&&meters+' m',surface].filter(valid).join(' · ')
 const group=c.GRUP_TR||[t.yas,t.irk].filter(valid).join(' ')
 const field=[group,r.atlar?.length&&r.atlar.length+' at'].filter(valid).join(' · ')
 const track=w[{'Çim':'CIM_TR',Kum:'KUM_TR',Sentetik:'SENTETIK_TR'}[surface]]
 const weather=[track&&'Pist '+track,w.HAVA_TR,(w.HAVA_TR||num(w.SICAKLIK))&&Number.isFinite(num(w.SICAKLIK))?w.SICAKLIK+' °C':''].filter(valid)
 const terms=String(c.BILGI_TR||'').split(', ').filter(part=>![kind,group,meters+' '+surface].includes(part)).join(', ')
 const prize=c.ikramiyeler?.[0]
 const facts=[prize&&'Birincilik '+String(prize).replace(/,00$/,'')+' '+(c.DOVIZ||''),valid(c.ENIYIDERECE)&&'En iyi derece '+c.ENIYIDERECE].filter(Boolean)
 const fold=x=>x.toLocaleLowerCase('tr-TR').replace(/ı/g,'i').trim()
 const key=fold([t.irk,kind].filter(valid).join(' '))
 const match=Object.keys(profiles.races||{}).filter(k=>key===fold(k)||key.startsWith(fold(k)+' ')).sort((a,b)=>b.length-a.length)[0]
 let history=''
 if(match){
  const [count,fav,longshot]=profiles.races[match]
  history='<div class="history">'+esc(match)+' · '+esc(count)+' koşu<br>Favori '+price(fav)+' · Sürpriz '+price(longshot)+'<br><small>Kesin ganyan bazında · Sürpriz ≥ 10</small></div>'
 }
 const line=x=>x?'<div>'+esc(x)+'</div>':''
 return '<section class="raceInfo"><b class="gold">'+esc(title||'Koşu bilgileri bekleniyor')+'</b>'+line(field)+line(weather.join(' · '))+line(facts.join(' · '))+line(terms&&'Şartlar · '+terms)+history+'</section>'
}
function detail(){
 const k=race,n=k.split('|')[1]
 const top='<div class="actions">'+btn('back','',icon('back')+' Geri')+'</div><h2>'+esc(hip)+' · '+esc(n)+'. Koşu · '+esc(data.plan[hip][n])+'</h2>'
 return top+raceInfo(data.cards[k])+'<div class="tabs">'+btn('tab','rank','Atlar',tab==='rank')+btn('tab','market','AGF ve ganyan',tab==='market')+'</div>'+(tab!=='rank'?market(k):podium(k)+ranking(k))
}
function officialResults(csv,h,date,plan,cards){
 const lines=String(csv||'').trim().split(/\r?\n/)
 const header=lines.shift().split(';')
 if(header[0]!==h||header[2]!==date.split('-').reverse().join('/'))return {}
 const out={}
 let key,names,table=false
 for(const line of lines){
  const start=line.match(/^(\d+)\. Ko[sş]u\b/i)
  if(start){
   key=plan[start[1]]?h+'|'+start[1]:null
   names=(cards[key]?.atlar||[]).map(a=>a.ad).filter(Boolean).sort((a,b)=>b.length-a.length)
   table=false
   continue
  }
  if(!key)continue
  if(line.startsWith('At No;At İsmi;')){table=true;continue}
  if(!table)continue
  const cols=line.split(';')
  if(!/^\d+$/.test(cols[0])||cols.length<14){table=false;continue}
  const text=cols[1].trim().replace(/\s+/g,' ')
  const name=names.find(n=>text===n||text.startsWith(n+' ')||text.startsWith(n+'('))
  if(!name)continue
  const scratch=/Koşmaz/i.test(text+' '+cols[12])
  if(!scratch&&!/^\d+[:.]\d+[.:]\d+/.test(cols[12].trim()))continue
  const f=out[key]??={}
  f[name]=[scratch?'Koşmaz':Number(cols[0]),num(cols[13])||null]
 }
 for(const k in out)if(!Object.values(out[k]).some(v=>v[0]===1))delete out[k]
 return out
}
function resultsFor(raw,h,d,plan){
 const out={}
 for(const r of raw?.kosular||[]){
  if(r.TARIH!==d.split('-').reverse().join('/')||!plan[r.NO])continue
  const f={}
  for(const a of r.atlar||[]){
   const name=a.AD?.trim(),rank=num(a.SONUC)
   if(name&&(a.KOSMAZ||Number.isInteger(rank)&&rank>0))f[name]=[a.KOSMAZ?'Koşmaz':rank,a.GANYAN]
  }
  if(Object.values(f).some(x=>x[0]===1))out[h+'|'+r.NO]=f
 }
 return out
}
function predictions(k){
 const [h,no]=k.split('|'),card=data.cards[k]||{},live=data.live?.[k]
 const morning=data.morning[h]?.find(r=>r.kosu==no)?.atlar||[]
 const groups=data.morning[h]?.find(r=>r.kosu==no)?.agf_yok?[]:[['Sabah',morning.map(a=>[a.ad,a.p])]]
 if(card.olusturma_tr&&new Date(card.olusturma_tr)<moment(k))
  groups.push(['10 dk',card.ten||card.atlar.map(a=>[a.ad,a.p_birlesik10])])
 if(live&&new Date(live.created)<moment(k))groups.push(['Son 5 dk',live.names.map((name,i)=>[name,live.p[i]])])
 for(const m of checkpoints){
  const snapshot=data.extra?.[k+'|'+m],label=m===5?'Son 5 dk':m+' dk'
  if(!Array.isArray(snapshot?.values)||groups.some(([l])=>l===label))continue
  const created=Date.parse(snapshot.created)
  if(created<moment(k)&&created<=Date.now()&&created>=moment(k)-m*60000)
   groups.push([label,snapshot.values])
 }
 const videoRows=horses(k).filter(a=>!a.raw?.KOSMAZ&&a.finish?.[0]!=='Koşmaz')
 if(videoRows.length&&videoRows.every(a=>Number.isFinite(a.independentP)))groups.push(['AGF’siz',videoRows.map(a=>[a.ad,a.independentP]).sort((a,b)=>a[0].localeCompare(b[0],'tr'))])
 const videoPick=raceVideo.predict(k,videoRows,videoRows.length)
 if(videoPick)groups.push(['Video · Görüntü ve spiker',videoPick.picks.map(([a,p])=>[a.ad,p])])
 const trial=experimental(k)
 if(trial)groups.push(['Form ve stil · Deneysel',trial.values])
 const candidate=archivePick(k)
 if(candidate)groups.push([candidate.label,candidate.values])
 return groups.filter(([,list])=>list.length&&list.every(([name,p])=>name&&Number.isFinite(p))).map(([label,list])=>[label,[...list].sort((a,b)=>b[1]-a[1])])
}
function compareRace(k){
 const result=data.finish?.[k]
 const winners=Object.keys(result||{}).filter(name=>Number(result[name][0])===1)
 const groups=predictions(k).map(([label,list])=>{
  const valid=winners.length===1&&list.every(([name])=>result[name]&&result[name][0]!=='Koşmaz')&&
   Object.keys(result).every(name=>result[name][0]==='Koşmaz'||list.some(([n])=>n===name))
  const rank=valid?list.findIndex(([name])=>name===winners[0])+1:0
  return {label,list,rank}
 })
 return {k,result,winners,groups}
}
const stages=['Sabah','60 dk','30 dk','10 dk','5 dk','1 dk']
const plotState=new Map()
function agfPair(k,rows,name,leg,legs,card,samples,start){
 const idx=leg-1,runner=rows.find(a=>a.ad===name)
 const morning=a=>morningReading(a,leg,legs,card).value
 const base=runner?morning(runner):NaN
 const valid=v=>Number.isFinite(v)&&v>=0&&v<=100
 const rawClock=card.source,rawKey='AGF'+leg
 const sample=samples.filter(s=>s.left>0&&s.left>=Math.ceil((start-Date.now())/60000)&&
  !s.map[name]?.[3]&&valid(num(s.map[name]?.[idx]))).at(-1)
 const useRaw=/^\d\d:\d\d$/.test(rawClock)&&rawClock<data.plan[k.split('|')[0]][k.split('|')[1]]&&
  new Date(day+'T'+rawClock+':00+03:00')<=new Date()&&valid(num(runner?.raw?.[rawKey]))&&(!sample||rawClock>=sample.clock)
 const clock=useRaw?rawClock:sample?.clock
 const read=a=>useRaw?num(a.raw?.[rawKey]):num(sample?.map[a.ad]?.[idx])
 const current=runner?read(runner):NaN
 const diff=Math.round(current*100)-Math.round(base*100)
 const change=!Number.isFinite(diff)?'Karşılaştırma için iki kayıt gerekli':diff===0?'Değişmedi':
  (diff>0?'↑ +':'↓ −')+(Math.abs(diff)/100).toFixed(2).replace('.',',')+' puan '+(diff>0?'yükseldi':'düştü')
 const field=rows.filter(a=>a.finish?.[0]!=='Koşmaz'&&!a.raw?.KOSMAZ&&(useRaw||!sample?.map[a.ad]?.[3]))
 function board(title,fn,format,cls){
  const list=field.map(a=>({name:a.ad,v:fn(a)})).sort((a,b)=>(valid(b.v)?b.v:-1)-(valid(a.v)?a.v:-1))
  const full=list.every(x=>valid(x.v))&&list.some(x=>x.v>0)
  const rank=x=>full&&x?1+list.filter(y=>y.v>x.v).length:null
  const selected=list.find(x=>x.name===name),n=rank(selected)
  const items=list.map(x=>'<div class="between'+(x===selected?' gold':'')+'"><span>'+(rank(x)??'—')+'. '+esc(x.name)+'</span><strong>'+format(x.v)+'</strong></div>').join('')
  return '<details class="agfBoard '+cls+'" data-name="'+esc(k+'|'+leg+'|'+cls)+'"><summary><span>'+title+'</span><strong>'+format(selected?.v)+'</strong><small>'+(n?n+'. favori':full?'Koşmaz':'Sıralama bekleniyor')+' · Tüm atlar ▾</small></summary>'+items+'</details>'
 }
 const html='<section class="agfPair">'+board('Resmî güncel AGF',read,price,'currentAGF')+
 board(morningReading(runner||{},leg,legs,card).label,morning,price,'morningAGF')+
 board('Sistem AGF',a=>a.morningP,pct,'modelAM')+
 '<b class="'+(diff>0?'rise':diff<0?'fall':'')+'">'+change+'</b><small>'+leg+'. altılı · '+(clock?'Son ölçüm '+esc(clock):'Ölçüm yok')+'</small></section>'
 return {html,base,current,left:clock?(start-new Date(day+'T'+clock+':00+03:00'))/60000:NaN}
}
function missingModel(k,m,name){
 if(![60,30,5,1].includes(m)||Date.now()<moment(k).getTime())return
 const row=data.replay?.[k+'|'+m]
 if(!row?.replay||!/^\d\d:\d\d$/.test(row.clock))return
 const left=(moment(k)-new Date(day+'T'+row.clock+':00+03:00'))/60000
 const value=row.values?.find(([n])=>n===name)?.[1]
 if(left>=m&&Number.isFinite(value))return {value,clock:row.clock}
}
function racePlot({k,groups,winners}){
 const key=day+'|'+k,state=plotState.get(key)||{}
 const card=data.cards[k]||{},legs=legsFor(k),leg=legs.includes(state.leg)?state.leg:legs[0]||1
 const lists=stages.map((s,i)=>groups.find(g=>g.label===(i===4?'Son 5 dk':s))?.list||[])
 const rows=horses(k)
 const names=[...new Set([...lists.flat().map(x=>x[0]),...rows.map(a=>a.ad),...winners])]
 if(!names.length)return ''
 const start=moment(k)
 const samples=sampleSeries(k).map(([clock,map])=>({clock,map,left:(start-new Date(day+'T'+clock+':00+03:00'))/60000}))
 const remaining=Math.ceil((start-Date.now())/60000)
 const last=lists.filter(l=>l.length).at(-1)||[]
 const moves=last.flatMap(([n,p],i)=>{
  const j=lists[0].findIndex(x=>x[0]===n)
  return j<0?[]:[{n,d:Math.round((p-lists[0][j][1])*1000)/10,from:j+1,to:i+1}]
 }).sort((a,b)=>b.d-a.d)
 const name=names.includes(state.name)?state.name:winners[0]||last[0]?.[0]||names[0]
 const pair=agfPair(k,rows,name,leg,legs,card,samples,start)
 const move=moves.find(x=>x.n===name)
 const fmt=x=>x.toFixed(1).replace('.',',')
 const signed=x=>(x>0?'+':'')+fmt(x)
 const board=(up,title)=>'<div class="'+(up?'rise':'fall')+'"><b>'+title+'</b>'+
  (moves.filter(x=>up?x.d>0:x.d<0).sort((a,b)=>up?b.d-a.d:a.d-b.d).slice(0,3).map(x=>'<button data-do="runner" data-value="'+esc(x.n)+'"><span>'+esc(x.n)+'</span>'+signed(x.d)+'</button>').join('')||'<small>—</small>')+'</div>'
 const points=[null,...checkpoints].map(m=>m===null?[]:[
  marketPoint(samples,name,leg-1,m,remaining),marketPoint(samples,name,2,m,remaining)])
 const replay=[]
 const values=points.map(([agf,odds],i)=>{
  const p=lists[i].find(x=>x[0]===name)?.[1]
  if(i){
   if(!Number.isFinite(p)&&!lists[i].length)replay[i]=missingModel(k,checkpoints[i-1],name)
   return [100*(p??replay[i]?.value),agf?.value,odds?.value]
  }
  const v=card.am?.[name],g=num(v?.[2])
  return [100*p,pair.base,!v?.[3]&&g>0&&g!==999.99?g:NaN]
 })
 const at=state.at??Math.max(0,values.map(v=>v.some(Number.isFinite)).lastIndexOf(true))
 const colors=['#71ed98','#64baff','#ffce60']
 const max=cols=>Math.max(1,...values.flatMap(v=>cols.map(i=>v[i])).filter(Number.isFinite))
 const scale=[Math.ceil(Math.max(max([0,1]),pair.current||0)/4)*4,Math.ceil(max([2])/4)*4]
 const X=i=>30+48*i
 let svg=''
 for(let i=0;i<=4;i++){
  const y=12+i*31
  svg+='<path stroke="#35485b" d="M30 '+y+'h240"/><text x="26" y="'+(y+3)+'" text-anchor="end">%'+scale[0]*(4-i)/4+'</text><text x="275" y="'+(y+3)+'">'+scale[1]*(4-i)/4+'</text>'
 }
 svg+='<path stroke="#ddd" stroke-dasharray="4 4" d="M'+X(at)+' 12v124"/>'
 if(legs.length&&Number.isFinite(pair.base))svg+='<path stroke="#fff" stroke-width="1.5" stroke-dasharray="5 4" d="M30 '+(136-124*pair.base/scale[0])+'h240"/>'
 colors.forEach((color,j)=>{
  let prev
  values.forEach((v,i)=>{
   if(!Number.isFinite(v[j]))return
   const y=136-124*v[j]/scale[j===2?1:0]
   if(prev)svg+='<line x1="'+X(prev.i)+'" y1="'+prev.y+'" x2="'+X(i)+'" y2="'+y+'" stroke="'+color+'" stroke-width="2" '+(prev.i+1<i?'stroke-dasharray="3 5"':'')+'/>'
   svg+='<circle cx="'+X(i)+'" cy="'+y+'" r="'+(at===i?4:3)+'" fill="'+color+'" stroke="white"/>'
   prev={i,y}
  })
 })
 if(legs.length&&Number.isFinite(pair.current)&&!checkpoints.includes(pair.left)){
  const i=checkpoints.findIndex(m=>m<pair.left)
  if(i>=0){
   const x=X(i===0 ? 0.5 : i+(checkpoints[i-1]-pair.left)/(checkpoints[i-1]-checkpoints[i]))
   const y=136-124*pair.current/scale[0]
   const prev=values.slice(0,i+1).map(v=>Number.isFinite(v[1])).lastIndexOf(true)
   if(prev>=0)svg+='<line x1="'+X(prev)+'" y1="'+(136-124*values[prev][1]/scale[0])+'" x2="'+x+'" y2="'+y+'" stroke="#64baff" stroke-width="2" stroke-dasharray="3 4"/>'
   svg+='<circle cx="'+x+'" cy="'+y+'" r="4" fill="#64baff" stroke="white"/>'
  }
 }
 const read=values[at]
 const amount=(v,j)=>!Number.isFinite(v)?'—':j===2?v.toFixed(2).replace('.',',')+' TL':'%'+fmt(v)
 const measurement=points[at].map((s,j)=>s?(j?'Ganyan':'AGF')+' · '+esc(s.clock)+' ('+s.left+' dk kala)':'').filter(Boolean).join('<br>')
 const current=last.find(x=>x[0]===name)
 return '<div class="racePlot" data-key="'+esc(k)+'">'+(last!==lists[0]&&moves.length?'<small>Sabaha göre tahmin değişimi · puan</small><div class="boards">'+board(true,'En çok yükselenler')+board(false,'En çok düşenler')+'</div>':'')+
 '<select aria-label="At seç">'+names.map(n=>'<option '+(n===name?'selected':'')+'>'+esc(n)+'</option>').join('')+'</select>'+
 (current&&(!legs.length||last!==lists[0])?'<div class="summary12"><small>Model tahmini · '+stages[lists.indexOf(last)]+'</small>'+pct(current[1])+(move&&last!==lists[0]?' <span class="'+(move.d<0?'fall':'rise')+'">'+signed(move.d)+' puan</span><small>Tahmin sırası '+move.from+'. → '+move.to+'.</small>':'')+'</div>':'')+
 (legs.length>1?'<div class="tabs">'+legs.map(l=>btn('plotLeg',l,l+'. altılı',l===leg)).join('')+'</div>':'')+
 (legs.length?pair.html:'')+
 '<div class="legend12">● Model　<span>● AGF</span>　<b>● Ganyan (TL)</b></div>'+
 (legs.length&&Number.isFinite(pair.base)?'<small class="baseline17">┄ Sabah AGF</small>':'')+
 '<svg viewBox="0 0 306 148" role="img" aria-label="Tahmin ve AGF solda yüzde, ganyan sağda TL">'+svg+'</svg>'+
 '<div class="steps12">'+stages.map((s,i)=>btn('stage',i,s,i===at)).join('')+'</div>'+
 '<div class="reading12">'+['Model',at===0?'Sabah AGF':'AGF','Ganyan'].map((label,j)=>'<div style="color:'+colors[j]+'"><small>'+label+'</small>'+amount(read[j],j)+'</div>').join('')+'</div>'+
 '<small>'+(replay[at]?'Model · sonradan hesaplandı · veri '+replay[at].clock+'<br>':'')+(measurement?measurement+'<br>':'')+(read.some(x=>!Number.isFinite(x))?(at&&remaining>checkpoints[at-1]?'Ölçüm bekleniyor<br>':'— Kayıt yok<br>'):'')+'Renkli kesikli çizgiler eksik ölçümleri bağlar.</small>'+
 (card.series?.length&&day<today()?'':btn('plotFetch',k,'Piyasa kayıtlarını getir'))+'</div>'
}
function setPlot(el,changes){
 const k=el.dataset.key,key=day+'|'+k
 plotState.set(key,{...plotState.get(key),...changes})
 el.outerHTML=racePlot(compareRace(k))
}
document.addEventListener('change',e=>{
 if(e.target.matches('.racePlot select'))setPlot(e.target.closest('.racePlot'),{name:e.target.value})
})
document.addEventListener('click',e=>{
 const svg=e.target.closest('.racePlot svg')
 if(!svg)return
 const rect=svg.getBoundingClientRect()
 setPlot(svg.closest('.racePlot'),{at:Math.min(5,Math.max(0,Math.floor(6*(e.clientX-rect.left)/rect.width)))})
})
function compactForecast(groups){
 const find=label=>groups.find(g=>g.label===label)
 const latest=['1 dk','Son 5 dk','10 dk','30 dk','60 dk'].map(find).find(Boolean)
 return [
  ['Güncel',latest],
  ['Sabah',find('Sabah')],['AGF’siz',find('AGF’siz')],
  ['Form ve Stil',find('Form ve stil · Deneysel')],
  ['Videolu',groups.find(g=>g.label.startsWith('Video · '))]
 ].filter(([,g])=>g).map(([label,g])=>({...g,label}))
}
function comparison(c,plot=false){
 const winner=c.winners.length?'Kazanan · <span class="won">'+esc(c.winners.join(' / '))+'</span>':'Sonuç bekleniyor'
 const rows=(plot?c.groups:compactForecast(c.groups)).map(({label,list,rank})=>{
  const badge=!c.result?'':!rank?'Puanlanmadı':rank===1?'İsabet':rank+'. tercih'
  const names=list.slice(0,3).map(([name,p],i)=>'<div class="between"><span class="'+(c.winners.includes(name)?'won':'')+'">'+(i+1)+'. '+esc(name)+'</span><span>'+pct(p)+'</span></div>').join('')
  return '<div class="pick"><div class="between"><small>'+label+'</small><b class="'+(rank===1?'mint':rank>3?'level2':'gold')+'">'+badge+'</b></div>'+names+'</div>'
 }).join('')
 return '<div class="forecast"><b>'+winner+'</b>'+(plot?racePlot(c):'')+(rows?(plot?'<details><summary>İlk 3 tahmin ve sonuçlar</summary>'+rows+'</details>':rows):'<p>Tahmin bekleniyor</p>')+'</div>'
}
// Tek dizin sorgusu tüm koşulara yeter. Eski tarihlerde de ham kayıtları kullan.
const marketLoads=new WeakMap()
async function loadMarketDay(){
 const d=day,target=data
 if(Date.now()-(marketLoads.get(target)||0)<150000)return
 marketLoads.set(target,Date.now())
 const folder='agf_kayit/'+d+'/'
 const [files,extra,replay]=await Promise.all([
  get('https://api.github.com/repos/'+repo+'/contents/veri/agf_kayit/'+d+'?ref='+branch,true),
  get(folder+'ara.json'),d==='2026-12-20'?get('tekrar-2026-12-20.json',true):get(folder+'tekrar.json')])
 if(day!==d||target!==data)return
 if(replay?.kosular)data.replay=replay.kosular
 if(extra?.kosular)data.extra=extra.kosular
 const tasks=[]
 for(const {name} of Array.isArray(files)?files:[]){
  const hit=/^([^_]+)_(\d{4})UTC_ebayi\.json$/.exec(name)
  if(!hit||!Object.prototype.hasOwnProperty.call(data.plan,hit[1]))continue
  const h=hit[1],clock=stamp(hit[2])
  if(minutes16(clock)<opening(h)-30||d>today()||d===today()&&clock>time())continue
  const keys=Object.entries(data.plan[h]).filter(([n,t])=>clock<t&&data.cards[h+'|'+n]).map(([n])=>n)
  if(!keys.some(n=>!data.cards[h+'|'+n].history?.includes(clock)))continue
  tasks.push(async()=>{
   const raw=await get(folder+name)
   if(!raw||day!==d||data!==target)return
   for(const n of keys){
    if(!raw[n])continue
    const k=h+'|'+n,c=data.cards[k],series=new Map(sampleSeries(k))
    const map={...series.get(clock)}
    for(const [horse,v] of Object.entries(raw[n])){
     if(Array.isArray(v))map[horse]=v.map((x,i)=>x??map[horse]?.[i])
    }
    series.set(clock,map)
    c.series=[...series].sort(([a],[b])=>a.localeCompare(b))
    c.history=[...new Set([...(c.history||[]),clock])]
   }
  })
 }
 while(tasks.length&&day===d&&target===data)await Promise.all(tasks.splice(-5).map(run=>run()))
 if(day!==d||target!==data)return
 cache()
 if(page==='report'&&!race)render()
}
function marketPoint(samples,name,index,minutes,remaining){
 if(remaining>minutes)return
 for(let i=samples.length-1;i>=0;i--){
  const s=samples[i],v=s.map[name]
  if(s.left<minutes||s.left>minutes+30||!v)continue
  if(v[3])return
  const value=num(v[index])
  if(Number.isFinite(value)&&(index===2?value>0&&value!==999.99:value>=0&&value<=100))
   return {...s,value}
 }
}

function report(){
 loadMarketDay()
 const races=Object.entries(data.plan).flatMap(([h,rs])=>Object.keys(rs).map(no=>compareRace(h+'|'+no)))
 const stats=['Sabah','AGF’siz','Video · Görüntü ve spiker','60 dk','30 dk','10 dk','Son 5 dk','1 dk','Arşiv adayı','Karma aday','Form ve stil · Deneysel'].map(label=>{
  const entries=races.map(c=>c.groups.find(g=>g.label===label)).filter(Boolean)
  if(!entries.length)return ''
  const scored=entries.filter(g=>g.rank)
  return '<h3>'+label+' · '+entries.length+' tahmin</h3>'+(scored.length?'<div class="stat">'+[1,3,5].map(n=>{
   const hits=scored.filter(g=>g.rank<=n).length
   return '<div><b>'+pct(hits/scored.length)+'</b><small>İlk '+n+' · '+hits+'/'+scored.length+'</small></div>'
  }).join('')+'</div>':'<small>Puanlanabilir sonuç bekleniyor</small>')
 }).join('')
 const previous=Object.keys(archive).filter(d=>d<day&&Object.keys(archive[d].finish).length).sort().pop()
 return modelStatus()+raceVideo.archivePanel()+'<h2>Günlük karne</h2>'+races.filter(c=>c.winners.length).length+' / '+races.length+' koşu sonuçlandı'+(stats||panel('Tahmin bekleniyor'))+
 '<p>İlk 1, 3 ve 5 oranları kazananın tahmin sırasına göre hesaplanır. Birden fazla kazanan veya uyuşmayan at listesi varsa puan verilmez.</p>'+
 (previous?btn('date',previous,'Önceki sonuçlar · '+previous):'')+
 '<h2>Tahmin ve sonuç</h2>'+races.map(c=>'<section class="panel raceScore"><button class="raceLink" data-do="race" data-value="'+esc(c.k)+'"><h3>'+esc(c.k.replace('|',' · '))+'. koşu ›</h3></button>'+comparison(c,true)+'</section>').join('')
}
const selectedLeg=new Map()
function winnerClass(k,name){
 return Number(data.finish?.[k]?.[name]?.[0])===1?' pickWinner':''
}
function applySystemAgf(card,field){
 if(card.piyasa_kaynak!=='AGF'||!(card.goruntu_koşuya_dk>0)||!Array.isArray(card.ten)||!field.length)return false
 const scores=new Map(card.ten)
 if(!field.every(a=>Number.isFinite(scores.get(a.ad))&&scores.get(a.ad)>=0))return false
 const total=field.reduce((sum,a)=>sum+scores.get(a.ad),0)
 if(!(total>0))return false
 for(const a of field)a.model=100*scores.get(a.ad)/total
 return true
}
function racePicks(k){
 const winners=Object.keys(data.finish?.[k]||{}).filter(name=>winnerClass(k,name))
 const banner=winners.length?'<div class="winnerBanner">✓ '+(winners.length>1?'Kazananlar':'Kazanan')+' · '+winners.map(name=>{
  const number=horses(k).find(a=>a.ad===name)?.no
  return (number?esc(number)+' ':'')+esc(name)
 }).join(' / ')+'</div>':'<small class="resultPending">Sonuç bekleniyor</small>'
 const [h,n]=k.split('|'),card=data.cards[k]||{},legs=legsFor(k)
 const leg=legs.find(i=>i===selectedLeg.get(day+k))||legs[0]
 const rows=horses(k).filter(a=>!a.raw?.KOSMAZ&&a.finish?.[0]!=='Koşmaz')
 const snapshot=card.series?.filter(([t])=>t<data.plan[h][n]&&(day<today()||day===today()&&t<=time())).at(-1)
 const archived=snapshot&&(!/^\d\d:\d\d$/.test(card.source)||snapshot[0]>card.source)
 const field=rows.filter(a=>!archived||!snapshot[1][a.ad]?.[3]).map(a=>({
  ad:a.ad,no:a.no,am:leg?morningReading(a,leg,legs,card).value:NaN,
  now:leg?num(archived?snapshot[1][a.ad]?.[leg-1]:a.raw?.['AGF'+leg]):NaN,
  independent:100*num(a.independentP),model:100*num(a.morningP)
 }))
 const updatedAgf=applySystemAgf(card,field)
 const assessment=assessRisk(k,card,rows)
 const {official:known,level,limit}=assessment
 const risk=assessment.risk?.sinif
 const complete=key=>field.length&&field.every(a=>Number.isFinite(a[key])&&a[key]>=0&&a[key]<=100)&&field.some(a=>a[key]>0)
 const eligible=complete('now')&&complete('model')&&limit
 const surprise=eligible?field.filter(a=>a.now>0&&a.now<10&&a.model>a.now)
  .sort((a,b)=>(b.model-b.now)-(a.model-a.now))[0]:null
 function group(key,label){
  const title='<div class="pickTitle">'+esc(label)+'</div>'
  const solo=key==='independent'
  if(!complete(key)||(!limit&&key!=='model'&&!solo))return title+'<small>'+(!solo&&!leg&&card.scope?.length===0&&key!=='model'?'Altılı dışında':'Veri bekleniyor')+'</small>'
  const order=updatedAgf&&key==='model'&&Array.isArray(card.secim_liste)?card.secim_liste:[]
  const tie=a=>order.includes(a.ad)?order.indexOf(a.ad):order.length
  const picks=[...field].sort((a,b)=>b[key]-a[key]||tie(a)-tie(b)||a.ad.localeCompare(b.ad,'tr')).slice(0,solo?ownLimit(field.map(a=>a[key])):limit||3)
  if(!updatedAgf&&key==='model'&&surprise&&!picks.includes(surprise))picks[picks.length-1]=surprise
  return title+picks.map(a=>'<div class="between pickHorse'+winnerClass(k,a.ad)+'"><span><b class="gold">'+esc(a.no||'·')+'</b> '+esc(a.ad)+(key==='model'&&a===surprise?' <em>Sürpriz</em>':'')+'</span><strong>'+ (key==='model'||solo?pct(a[key]/100):price(a[key]))+'</strong></div>').join('')
 }
 const tabs=legs.length>1?'<div class="tabs">'+legs.map(i=>btn('pickLeg',i,i+'. altılı',i===leg)).join('')+'</div>':''
 const status=limit?'<span class="level'+level+'">'+(known?'Risk':'Ön risk')+' · '+risk+' · '+Math.min(limit,field.length)+' at</span>':'Risk bekleniyor'
 const clock=archived?snapshot[0]:card.source
 return '<section class="panel racePicks" data-key="'+esc(k)+'"><button class="between" data-do="race" data-value="'+esc(k)+'"><b>'+esc(n)+'. Koşu · '+esc(h)+' · '+esc(data.plan[h][n])+'</b>'+icon('next')+'</button>'+
 '<div class="between"><small>'+status+'</small><small>'+esc(clock||'')+'</small></div>'+banner+tabs+
 group('am',leg&&field.length?morningReading(rows[0],leg,legs,card).label:'Resmî sabah AGF')+
 group('now','Resmî güncel AGF')+group('model',updatedAgf?'Sistem AGF · Güncel tahmin':'Sistem AGF · Sabah')+
 '<div class="pickTitle gold">Sürpriz adayı</div>'+(surprise?'<b class="'+winnerClass(k,surprise.ad)+'">'+esc(surprise.no||'')+' '+esc(surprise.ad)+'</b><br><small>Güncel '+price(surprise.now)+' · Sistem '+pct(surprise.model/100)+'</small>':'<small>'+(eligible?'Uygun aday yok':'Karşılaştırma için AGF bekleniyor')+'</small>')+group('independent','AGF’siz tahmin')+raceVideo.panel(k,assessment.field,videoLimit(assessment.pred),assessment.pred)+'</section>'
}
function predictionPage(tracks){
 const links=tracks.map((h,i)=>btn('pickTrack',i,esc(h)+'<small>'+Object.keys(data.plan[h]).length+' koşu</small>')).join('')
 return '<h2>Koşu Tahminleri</h2><div class="pickTracks">'+links+'</div><p>AGF, AGF’siz ve videolu tahminler kendi puanlarına göre 3, 4 veya 5 at seçer. Görüntü ve spiker tek sıralama oluşturur.</p>'+
 '<small>Güncel AGF’si %10’un altında olan atlar arasında sistemin en fazla puan farkıyla öne çıkardığı aday, Sistem AGF listesinde bir yer alır.</small>'+
 tracks.map((h,i)=>'<h3 id="pick-track-'+i+'" class="pickHeading" tabindex="-1">'+esc(h)+'</h3>'+Object.keys(data.plan[h]).sort((a,b)=>a-b).map(n=>racePicks(h+'|'+n)).join('')).join('')
}
function render(){
 $('nav').innerHTML=Object.keys(labels).map(s=>btn('page',s,icon(s)+labels[s],s===page)).join('')
 const tracks=Object.keys(data.plan||{})
 let body=''
 if(!tracks.length){
  body=(waiting?'':panel('Seçili güne ait program alınamadı. Kayıtlı bir tarih seçebilirsin.'))+Object.keys(archive).sort().reverse().map(d=>btn('date',d,d)).join('')
 }else if(race&&keys().includes(race))body=detail()
 else if(page==='report')body=report()
 else if(page==='picks')body=predictionPage(tracks)
 else body='<div class="track">'+tracks.map(h=>btn('hip',h,esc(h),hip===h)).join('')+'</div>'+home()
 $('#content').innerHTML=(waiting?'<div class="notice" role="status"><b>Bugünün yarış programı bekleniyor</b><br>'+(tracks.length?'Dünün kayıtları · '+day+'<br>':'')+'Program gelince otomatik olarak bugüne geçilecek.</div>':day<today()?'<div class="notice">Arşiv · '+day+'</div>':'')+body+'<p>Türkiye saati · '+(data.program&&!data.checked?'eBayi programı':'GitHub kayıtları')+'<br>Uygulama açıkken 5 dakikada bir kontrol edilir. Veri yayını gecikebilir.</p>'
 clock()
}
function back(){if(!race)return false;race='';marketId++;render();return true}
document.addEventListener('click',e=>{
 const b=e.target.closest('button[data-do]');if(!b)return
 const a=b.dataset.do,v=b.dataset.value
 if(a==='plotFetch'){prices(v);return}
 if(['stage','runner','plotLeg'].includes(a)){
  setPlot(b.closest('.racePlot'),a==='stage'?{at:Number(v)}:a==='runner'?{name:v}:{leg:Number(v)})
  return
 }
 if(a==='date'){if(waiting)page=returnPage;waiting=false;day=v;race='';load();return}
 if(a==='page'){page=v;race=''}
 if(a==='hip'){hip=v;race=''}
 if(a==='back'){back();return}
 if(a==='race'){race=v;hip=v.split('|')[0];tab=page==='market'?'market':'rank';metric=0;marketMsg=''}
 if(a==='pickTrack'){
  const heading=$('#pick-track-'+Number(v))
  if(heading){heading.focus({preventScroll:true});heading.scrollIntoView({block:'start'})}
  return
 }
 if(a==='pickLeg'){
  const el=b.closest('.racePicks'),k=el.dataset.key
  selectedLeg.set(day+k,Number(v))
  el.outerHTML=racePicks(k)
  return
 }
 if(a==='tab')tab=v
 if(a==='metric')metric=Number(v)
 render()
 if((a==='race'||a==='tab')&&tab!=='rank')prices()
 if(!['metric','tab'].includes(a))scrollTo(0,0)
})
$('#date').onchange=e=>{if(e.target.value){if(waiting)page=returnPage;waiting=false;day=e.target.value;race='';load()}}
$('#refresh').innerHTML=icon('reload')
async function refresh(manual=false){
 const open=[...document.querySelectorAll('details[open]')].map(x=>x.dataset.name)
 await load()
 if(race&&keys().includes(race)&&(manual||tab!=='rank'))await prices(undefined,manual)
 document.querySelectorAll('details').forEach((x,i)=>x.open=open.includes(x.dataset.name))
}
$('#refresh').onclick=()=>refresh(true)
window.addEventListener('beforeinstallprompt',e=>{e.preventDefault();$('#install').hidden=false;$('#install').onclick=()=>{e.prompt();$('#install').hidden=true}})
if('serviceWorker' in navigator&&location.hostname!=='appassets.androidplatform.net')navigator.serviceWorker.register('./sw.js').catch(()=>{})
setInterval(clock,1000)
let currentDay=today(),ready=false,resumeTimer
function checkUpdates(force=false){
 if(!ready||document.hidden)return
 const now=today()
 if(now!==currentDay&&day===currentDay&&!waiting){if(data.plan)archive[day]=data;day=now;race='';hip=''}
 currentDay=now
 if(force||waiting||day>=now)return refresh()
}
function resumeUpdates(){
 clearTimeout(resumeTimer)
 resumeTimer=setTimeout(()=>checkUpdates(true),250)
}
document.addEventListener('visibilitychange',()=>{if(!document.hidden)resumeUpdates()})
setInterval(()=>checkUpdates(),5*60*1000)
Promise.all([get('archive.json',true),get('profiles.json',true),get('style-data.json',true),get('video.json',true)]).then(([a,p,db,video])=>{raceVideo.start(video);formDB=db||{};archive=a||{};profiles=p||{};ready=true;load()})
