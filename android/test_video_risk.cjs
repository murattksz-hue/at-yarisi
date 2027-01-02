const assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs')
const code=fs.readFileSync('web/app.js','utf8')
const market=[45,26,15,8,6]
const rows=market.map((AGF1,i)=>({ad:String(i),raw:{AGF1}}))
const db=new Map(),model={seen:5,measured:new Set(rows.map(a=>a.ad))}
const ctx={localStorage:{setItem:(k,v)=>db.set(k,v),getItem:k=>db.get(k),removeItem:k=>db.delete(k)},day:'2030-05-12',today:()=>ctx.day,selectedLeg:new Map(),legsFor:()=>[1],moment:()=>new Date(Date.now()+60000),data:{finish:{}},raceVideo:{predict:()=>model},num:Number,morningReading:()=>({value:NaN})}
const assess=vm.runInNewContext(code.slice(code.indexOf('function preliminary'),code.indexOf('function riskPanel'))+';assessRisk',ctx)
function run(mass,base='düşük'){
 model.picks=rows.map((a,i)=>[a,i<3?(1-mass)/3:mass/2])
 return assess('Adana|1',{dailyRisk:{sinif:base}},rows)
}
assert.equal(run(.1).limit,3)
assert.equal(run(.25).limit,3)
assert.equal(run(.4).limit,3)
assert.equal(run(.1,'yüksek').limit,5)
model.seen=2
assert.equal(run(.5).limit,3)
model.seen=5
assert.equal(run(.42).limit,3)
ctx.data.finish['Adana|1']={A:[1]}
assert.equal(run(.1).limit,3)
console.log('PASS')

const horses=vm.runInNewContext(code.slice(code.indexOf('function horses('),code.indexOf('function freezeAgf('))+';horses',ctx)
const k='Adana|1'
ctx.data.cards={[k]:{atlar:rows,independent:rows.map((a,i)=>({ad:a.ad,p:5-i}))}}
ctx.data.morning={Adana:[{kosu:1,atlar:rows.map((a,i)=>({ad:a.ad,p:i+1}))}]}
const weights=()=>horses(k).sort((a,b)=>a.ad.localeCompare(b.ad))
const before=weights()
ctx.data.morning.Adana[0].atlar[0].p=500
assert.deepEqual(weights().map(a=>a.independentP),before.map(a=>a.independentP))
const am=weights().map(a=>a.morningP)
ctx.data.cards[k].independent[0].p=900
assert.deepEqual(weights().map(a=>a.morningP),am)
console.log('PASS separate scores')
