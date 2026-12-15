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
watch:'M5 3H19V21L12 16L5 21Z',report:'M4 20V13H8V20ZM10 20V4H14V20ZM16 20V9H20V20Z',
reload:'M20 10A8 8 0 1 0 19 17M20 4V10H14',next:'M9 6L15 12L9 18',back:'M15 6L9 12L15 18'}
const icon=id=>'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="'+icons[id]+'"/></svg>'
const labels={program:'Program',market:'AGF',watch:'Takip',report:'Karne'}
let page='program',day=today(),hip='',race='',tab='rank',data={},archive={},loading=0,marketId=0
let bookmarks=JSON.parse(localStorage.getItem('watch')||'[]')
const repo='murattksz-hue/at-yarisi', branch='ccr-3087f440-aokn7a'
const url='https://raw.githubusercontent.com/'+repo+'/'+branch+'/veri/'
const encoded=path=>path.split('/').map(encodeURIComponent).join('/')
async function get(path,absolute=false){
 const c=new AbortController(), timer=setTimeout(()=>c.abort(),12000)
 try{
  const res=await fetch(absolute?path:url+encoded(path),{signal:c.signal,cache:'no-store',credentials:'omit'})
  if(!res.ok)return null
  return await res.json()
 }catch{return null}finally{clearTimeout(timer)}
}
function notify(msg){$('#toast').textContent=msg;clearTimeout(notify.timer);notify.timer=setTimeout(()=>$('#toast').textContent='',3500)}
function cache(){
 try{localStorage.setItem('recent',JSON.stringify({day,data}))}catch{notify('Telefonda kayıt alanı yetersiz.')}
}
function updateStatus(msg){$('#status').textContent=msg}
function pickHip(){if(!data.plan?.[hip])hip=Object.keys(data.plan||{})[0]||''}
async function load(){
 const id=++loading,d=day
 $('#date').value=day
 const saved=JSON.parse(localStorage.getItem('recent')||'null')
 data=saved?.day===d?saved.data:archive[d]||{}
 $('#dateText').textContent=new Date(d+'T12:00:00+03:00').toLocaleDateString('tr-TR',{...tz,day:'numeric',month:'short',year:'numeric'})
 pickHip();render();updateStatus('Kontrol ediliyor…')
 const plan=await get('plan/'+d+'.json')
 if(id!==loading)return
 if(!plan?.kosular){
  updateStatus(data.checked?'Kayıtlı · '+data.checked:data.program?'eBayi · Kayıtlı program':data.plan?'Cihazdaki arşiv':'Veri alınamadı')
  return
 }
 const cities=Object.keys(plan.kosular)
 const [early,live,times,finish,info,...cards]=await Promise.all(['tahminler_10dk/'+d+'.json','ogrenme/canli/'+d+'.json','agf_kayit/'+d+'/ilk_zaman.json','denetim/sonuc/'+d+'.json','hipodrom_sicil/'+d+'_analiz.json',...cities.map(h=>'tahminler/'+d+'_'+h+'.json')].map(s=>get(s)))
 if(id!==loading)return
 const old=data
 if(d===today()&&old.checked){
  for(const h of cities)if(times?.[h]?.tjk&&!old.times?.[h]?.tjk)notify(h+' ilk AGF kaydı geldi.')
  for(const k of Object.keys(finish||{}))if(bookmarks.includes(d+'|'+k)&&!old.finish?.[k])notify(k.replace('|',' ')+'. koşu sonucu geldi.')
 }
 data={...old,plan:plan.kosular,checked:time(),times:times||old.times||{},finish:finish||old.finish||{},cards:{...old.cards},morning:{...old.morning},live:{...old.live},errors:Object.keys(plan.hatalar||{}).length}
 for(const [i,h] of cities.entries()){
  if(cards[i])data.morning[h]=cards[i]
  if(cards[i]&&!old.morning?.[h]&&d===today())notify(h+' sabah tahmini kaydedildi.')
  for(const no of Object.keys(data.plan[h])){
   const k=h+'|'+no, r=early?.kosular?.[k], x=info?.[h]?.[no]
   const card=data.cards[k]||{}
   const draft=data.morning[h]?.find(y=>y.kosu==no)
   const rows=r?.atlar||draft?.atlar||card.atlar||[]
   data.cards[k]={...card,...r,grup:x?.grup||card.grup,atlar:rows.map(a=>{
    const t=x?.atlar?.[a.ad]||{},prev=card.atlar?.find(b=>a.ad===b.ad)
    return {ad:a.ad,no:a.no||prev?.no,p_birlesik10:a.p_birlesik10??prev?.p_birlesik10,p_piyasa10:a.p_piyasa10??prev?.p_piyasa10,jokey:t.jokey||prev?.jokey,kilo:t.kilo??prev?.kilo,hp:t.hp??prev?.hp}
   })}
   const l=live?.[k]
   if(l)data.live[k]={names:Object.keys(l.rows),p:l.p.aktif,created:l.created,arm:l.calibration?.enabled?'A kalibre':l.active?.arm||'A'}
  }
 }
 cache();pickHip();render();updateStatus('Plan kontrolü · '+data.checked)
}
function keys(){return Object.keys(data.plan?.[hip]||{}).map(n=>hip+'|'+n)}
const moment=k=>new Date(day+'T'+data.plan[k.split('|')[0]][k.split('|')[1]]+':00+03:00')
const stamp=s=>s?String((Number(s.slice(0,2))+3)%24).padStart(2,'0')+':'+s.slice(2,4):'—'
const btn=(a,value,text,on=false)=>'<button data-do="'+a+'" data-value="'+esc(value)+'" class="'+(on?'on':'')+'">'+text+'</button>'
const panel=msg=>'<div class="panel"><p>'+msg+'</p></div>'
function row(k){
 const [h,n]=k.split('|'),r=data.cards[k]||{},finish=data.finish?.[k],t=data.plan[h][n],g=r.grup||{}
 const line=[r.tip?.tur||g.tur,(g.mesafe||r.tip?.mesafe)?(g.mesafe||r.tip.mesafe)+' m':'',g.zemin||r.tip?.pist].filter(x=>x&&x!=='?').join(' · ')
 const text=finish?'Sonuç':data.live?.[k]?'5 dk':r.olusturma_tr?'10 dk':r.atlar?.length?r.atlar.length+' at':'Bekliyor'
 return '<button class="row" data-do="race" data-value="'+esc(k)+'"><span class="time">'+esc(t)+'</span><div><b>'+esc(n)+'. Koşu</b><small>'+esc(line||h)+'</small></div><span class="badge">'+text+'</span>'+icon('next')+'</button>'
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
 const agf=times.tjk_tam?'Tam AGF · '+stamp(times.tjk_tam):times.tjk?'İlk AGF · '+stamp(times.tjk):'AGF kaydı bekleniyor'
 const hero='<section class="hero"><div class="eyebrow">'+(n?'SIRADAKİ START':'GÜNÜN ÖZETİ')+'</div><h2>'+next+'</h2><p>'+tag+'</p><span class="pill">'+agf+'</span></section>'
 const market=page==='market'?'<div class="panel"><h3>İlk yayın · TSİ</h3><div class="between"><span>TJK '+stamp(times.tjk)+'</span><span>eBayi '+stamp(times.ebayi)+'</span></div><p>Oranların zaman içindeki değişimini görmek için koşu seç.</p></div>':''
 return hero+market+'<div class="between"><h2>'+list.length+' koşu</h2><small>'+(frozen?'Sabah tahmini sabitlendi':'Sabah tahmini bekleniyor')+'</small></div>'+list.map(row).join('')
}
function horses(k){
 const r=data.cards[k]||{},l=data.live?.[k],m=data.morning[hip]?.find(x=>x.kosu==k.split('|')[1])
 return (r.atlar||m?.atlar||[]).map(x=>{
  const z=m?.atlar.find(a=>a.ad===x.ad)
  return {...x,no:x.no||z?.no,prob:l?l.p[l.names.indexOf(x.ad)]:x.p_birlesik10??z?.p,agf:m?.agf_yok?null:z?.agf,finish:data.finish[k]?.[x.ad]}
 }).sort((a,b)=>(b.prob??0)-(a.prob??0))
}
function ranking(k){
 const rows=horses(k),r=data.cards[k],live=data.live?.[k]
 if(!rows.length)return panel('At listesi henüz alınamadı.')
 const src=live?'Son 5 dk · '+esc(live.arm):r?.olusturma_tr?'10 dk tahmini':data.morning[hip]?.length?'Sabah tahmini':'Program · Tahmin bekleniyor'
 return '<div class="between"><h3>'+src+'</h3><small>Risk '+esc(r?.surpriz_riski)+'</small></div><p>Ayrıntılar için at adına dokun.</p>'+rows.map((a,i)=>{
  const p=num(a.prob),result=a.finish?.[0]
  return '<details><summary><div class="rowHead between"><span class="gold">'+esc(a.no||'•')+'</span><span class="horse">'+esc(a.ad)+'</span><b class="mint">'+pct(p)+'</b></div><small>'+esc(a.jokey||'Jokey bilgisi yok')+(result?' · '+(typeof result==='number'?result+'. sıra':esc(result)):'')+'</small>'+(Number.isFinite(p)?'<div class="bar"><i style="width:'+Math.max(0,Math.min(100,p*100))+'%"></i></div>':'')+'</summary><p>Kilo '+esc(a.kilo)+' kg · HP '+esc(a.hp)+'<br>Sabah AGF '+pct(a.agf)+' · 10 dk piyasa '+pct(a.p_piyasa10)+'<br>Kesin ganyan '+esc(a.finish?.[1])+'</p></details>'
 }).join('')
}
function graph(points){
 if(points.length<2)return ''
 const high=Math.max(...points),low=Math.min(...points)
 const coords=points.map((v,i)=>[4+292*i/(points.length-1),high===low?35:63-54*(v-low)/(high-low)].join(',')).join(' ')
 return '<svg class="chart" viewBox="0 0 300 70" preserveAspectRatio="none" aria-label="Ölçüm sırasına göre eğilim"><path d="M0 65H300M0 35H300M0 5H300" stroke="#314358"/><polyline points="'+coords+'" stroke="#59debb" fill="none" stroke-width="2.5"/></svg>'
}
let metric=0,marketMsg=''
function market(k){
 const series=data.cards[k]?.series||[]
 const choose='<div class="tabs">'+['AGF 1','AGF 2','Ganyan'].map((s,i)=>btn('metric',i,s,i===metric)).join('')+'</div>'
 const names=[...new Set(series.flatMap(s=>Object.keys(s[1])))]
 const seriesFor=name=>series.filter(s=>s[1][name]&&!s[1][name][3]&&Number.isFinite(num(s[1][name][metric]))).map(s=>[s[0],num(s[1][name][metric])])
 const items=names.map(name=>[name,seriesFor(name)]).filter(a=>a[1].length)
 const format=v=>v.toFixed(2).replace('.',',')
 return choose+'<p>'+esc(marketMsg)+'</p>'+(items.length?'<p>eBayi · Ölçüm sırasına göre, TSİ</p>'+items.map(([name,pts])=>{
  const first=pts[0],last=pts[pts.length-1]
  return '<div class="panel"><div class="between"><b>'+esc(name)+'</b><b class="mint">'+(metric<2?'%':'')+format(last[1])+'</b></div>'+graph(pts.map(p=>p[1]))+'<small>'+esc(first[0])+' · '+format(first[1])+' → '+esc(last[0])+' · '+format(last[1])+' ('+pts.length+' kayıt)</small></div>'
 }).join(''):panel('Bu ölçüm için veri bulunmuyor. Altılı dışındaki koşularda ganyan sekmesine bak.'))
}
async function prices(){
 const id=++marketId,k=race,d=day,h=hip,no=k.split('|')[1],card=data.cards?.[k]
 if(!card||card.series?.length&&d<today())return
 marketMsg='Ölçümler aranıyor…';render()
 const files=await get('https://api.github.com/repos/'+repo+'/contents/veri/agf_kayit/'+d+'?ref='+branch,true)
 if(id!==marketId||race!==k||d!==day||tab!=='market')return
 let list=(Array.isArray(files)?files:[]).map(f=>f.name).filter(n=>n.startsWith(h+'_')&&/_\d{4}UTC_ebayi\.json$/.test(n)).map(name=>{
  const clock=stamp(name.split('_')[1])
  return {name,clock,mins:(moment(k)-new Date(d+'T'+clock+':00+03:00'))/60000}
 }).filter(a=>a.mins>0&&a.mins<=125).sort((a,b)=>b.mins-a.mins).slice(-14)
 const series=[]
 for(let i=0;i<list.length;i+=4){
  if(id!==marketId)return
  const group=list.slice(i,i+4)
  const res=await Promise.all(group.map(a=>get('agf_kayit/'+d+'/'+a.name)))
  res.forEach((r,j)=>{if(r?.[no])series.push([group[j].clock,r[no]])})
 }
 if(id!==marketId||race!==k||d!==day||tab!=='market')return
 if(series.length){card.series=series;cache()}
 marketMsg=!Array.isArray(files)?'GitHub ölçümleri alınamadı.':series.length?'Son kayıt · '+series[series.length-1][0]:'Starta son 125 dakika içinde kayıt bekleniyor.'
 render()
}
function detail(){
 const k=race,n=k.split('|')[1],saved=bookmarks.includes(day+'|'+k)
 const top='<div class="actions">'+btn('back','',icon('back')+' Geri')+btn('save','',saved?'Takipte ✓':'Takibe al +')+'</div><h2>'+esc(hip)+' · '+esc(n)+'. Koşu · '+esc(data.plan[hip][n])+'</h2>'
 return top+'<div class="tabs">'+btn('tab','rank','Atlar',tab==='rank')+btn('tab','market','AGF ve ganyan',tab==='market')+'</div>'+(tab==='market'?market(k):ranking(k))
}
function report(){
 const ready=Object.keys(data.finish||{})
 const hits=[0,0,0];let count=0
 for(const k of ready){
  const a=data.cards[k]?.atlar||[],f=data.finish[k]
  const winner=Object.keys(f).filter(name=>f[name][0]===1)
  if(winner.length!==1||!a.length||a.some(x=>x.p_birlesik10==null||!f[x.ad]||f[x.ad][0]==='Koşmaz'))continue
  const place=[...a].sort((x,y)=>y.p_birlesik10-x.p_birlesik10).findIndex(x=>x.ad===winner[0])
  if(place<0)continue
  count++;[1,3,5].forEach((n,i)=>{if(place<n)hits[i]++})
 }
 const previous=Object.keys(archive).filter(d=>d<day&&Object.keys(archive[d].finish).length).sort().pop()
 return '<h2>Günlük karne</h2>'+(count?'<p>10 dk tahmini · '+count+' tek kazananlı koşu</p><div class="stat">'+hits.map((n,i)=>'<div><b>'+pct(n/count)+'</b><small>İlk '+[1,3,5][i]+' · '+n+'/'+count+'</small></div>').join('')+'</div>':panel('Bu gün için puanlanabilir sonuç bekleniyor.'))+
 (previous?btn('date',previous,'Önceki sonuçlar · '+previous):'')+
 '<h2>Kazananlar</h2>'+ready.map(k=>'<button class="row" data-do="race" data-value="'+esc(k)+'"><div><small>'+esc(k.replace('|',' · '))+'. koşu</small><b>'+esc(Object.keys(data.finish[k]).filter(a=>data.finish[k][a][0]===1).join(' / '))+'</b></div>'+icon('next')+'</button>').join('')+
 '<p>Tek kazananı olmayan veya tahmin listesinden koşmayan at çıkan koşular puanlanmaz. Başarı oranları gelecek sonuçları garanti etmez.</p>'
}
function render(){
 $('nav').innerHTML=Object.keys(labels).map(s=>btn('page',s,icon(s)+labels[s],s===page)).join('')
 const tracks=Object.keys(data.plan||{})
 let body=''
 if(!tracks.length){
  body=panel('Seçili güne ait program alınamadı. Kayıtlı bir tarih seçebilirsin.')+Object.keys(archive).sort().reverse().map(d=>btn('date',d,d)).join('')
 }else if(race&&keys().includes(race))body=detail()
 else if(page==='report')body=report()
 else if(page==='watch'){
  const list=bookmarks.filter(x=>x.startsWith(day+'|')).map(x=>x.slice(11)).filter(k=>data.plan[k.split('|')[0]]?.[k.split('|')[1]])
  body='<h2>Takip ettiklerim</h2><p>Uygulama ekranda açıkken son 10 dakikada hatırlatma gösterilir.</p>'+(list.length?list.map(k=>'<small>'+esc(k.split('|')[0])+'</small>'+row(k)).join(''):panel('Seçili gün için takip ettiğin koşu yok. Koşuyu açıp “Takibe al”a dokun.'))
 }else body='<div class="track">'+tracks.map(h=>btn('hip',h,esc(h),hip===h)).join('')+'</div>'+home()
 $('#content').innerHTML=(day<today()?'<div class="notice">Arşiv · '+day+'</div>':'')+body+'<p>Türkiye saati · '+(data.program&&!data.checked?'eBayi programı':'GitHub kayıtları')+'<br>Uygulama açıkken 3 dakikada bir kontrol edilir. Veri yayını gecikebilir.</p>'
 clock()
}
function back(){if(!race)return false;race='';marketId++;render();return true}
document.addEventListener('click',e=>{
 const b=e.target.closest('button[data-do]');if(!b)return
 const a=b.dataset.do,v=b.dataset.value
 if(a==='date'){day=v;race='';load();return}
 if(a==='page'){page=v;race=''}
 if(a==='hip'){hip=v;race=''}
 if(a==='back'){back();return}
 if(a==='race'){race=v;hip=v.split('|')[0];tab=page==='market'?'market':'rank';metric=0;marketMsg=''}
 if(a==='save'){
  const k=day+'|'+race
  bookmarks=bookmarks.includes(k)?bookmarks.filter(x=>x!==k):[...bookmarks,k]
  localStorage.setItem('watch',JSON.stringify(bookmarks))
  notify(bookmarks.includes(k)?'Takibe eklendi':'Takipten çıkarıldı')
 }
 if(a==='tab')tab=v
 if(a==='metric')metric=Number(v)
 render()
 if((a==='race'||a==='tab')&&tab==='market')prices()
 if(!['metric','save','tab'].includes(a))scrollTo(0,0)
})
$('#date').onchange=e=>{if(e.target.value){day=e.target.value;race='';load()}}
$('#refresh').innerHTML=icon('reload')
async function refresh(){
 const open=[...document.querySelectorAll('details')].map(x=>x.open)
 await load()
 if(race&&tab==='market'&&keys().includes(race))await prices()
 document.querySelectorAll('details').forEach((x,i)=>x.open=!!open[i])
}
$('#refresh').onclick=refresh
window.addEventListener('beforeinstallprompt',e=>{e.preventDefault();$('#install').hidden=false;$('#install').onclick=()=>{e.prompt();$('#install').hidden=true}})
if('serviceWorker' in navigator&&location.hostname!=='appassets.androidplatform.net')navigator.serviceWorker.register('./sw.js').catch(()=>{})
setInterval(clock,1000)
function reminders(){
 if(document.hidden||!data.plan||day!==today())return
 for(const entry of bookmarks){
  const [d,h,n]=entry.split('|')
  if(d!==day||!data.plan[h]?.[n]||localStorage.getItem('alarm:'+entry))continue
  const left=moment(h+'|'+n)-Date.now()
  if(left>0&&left<=600000){
   localStorage.setItem('alarm:'+entry,'1')
   notify(h+' '+n+'. koşuya '+Math.ceil(left/60000)+' dakika kaldı.')
  }
 }
}
setInterval(reminders,15000)
document.addEventListener('visibilitychange',reminders)
let currentDay=today()
setInterval(()=>{
 if(document.hidden)return
 if(currentDay!==today()&&day===currentDay){day=today();race='';hip=''}
 currentDay=today()
 if(day===currentDay)refresh()
},180000)
fetch('archive.json').then(r=>r.json()).then(x=>{archive=x}).catch(()=>{}).finally(load)
