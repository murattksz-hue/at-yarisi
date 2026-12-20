const fs=require('fs'),assert=require('node:assert/strict')
const {formPick,formHistory}=require('./web/form.js')
const db=require('./web/style-data.json')
const mock={ids:{A:1},history:{1:[[20200101,1],[20200102,2]]},video:{1:[[20200102,'kaçak']]}}
assert.equal(formHistory(mock,'2020-01-02','A').starts,1)
assert.equal(formHistory(mock,'2020-01-02','A').front,0)
assert.equal(formHistory(mock,'2020-01-03','A').front,1)
const root='../veri/',read=p=>JSON.parse(fs.readFileSync(root+p))
const rows=[]
for(const file of fs.readdirSync(root+'tahminler_10dk').filter(x=>x.endsWith('.json'))){
 const day=file.slice(0,10),res=read('denetim/sonuc/'+file)
 for(const [k,c] of Object.entries(read('tahminler_10dk/'+file).kosular)){
  if(!(Date.parse(c.olusturma_tr)<Date.parse(day+'T'+c.saat+':00+03:00')))continue
  const finish=Object.entries(res[k]||{}).filter(([,v])=>v[0]!=='Koşmaz')
  const winners=finish.filter(([,v])=>v[0]===1)
  const base=c.atlar.map(a=>[a.ad,a.p_birlesik10]).sort((a,b)=>b[1]-a[1])
  if(winners.length!==1||finish.length!==base.length||!finish.every(([n])=>base.some(([x])=>n===x)))continue
  const pick=formPick(db,day,base)
  if(!pick)continue
  const form=formPick(db,day,base,{},false)
  const rank=l=>1+l.findIndex(([n])=>n===winners[0][0])
  assert(Math.abs(1-pick.values.reduce((s,[,p])=>s+p,0))<1e-8)
  rows.push([day,k,c.tip.tur,winners[0][0],pick.seen,rank(base),rank(form.values),rank(pick.values),Number(form.values.some(([n,p],i)=>n!==pick.values[i][0]||p!==pick.values[i][1]))])
 }
}
for(const sample of [rows,rows.filter(r=>r[2].includes('Handikap')),rows.filter(r=>r[8])])
 console.log(sample.length,[5,6,7].map(i=>[1,3,5].map(n=>sample.filter(r=>r[i]<=n).length)))
fs.writeFileSync(process.argv[2],'\ufeffTarih;Koşu;Tür;Kazanan;Video gözlemli at;10 dk sırası;Form sırası;Form ve stil sırası;Video skoru etkiledi\n'+rows.map(r=>r.join(';')).join('\n'))
