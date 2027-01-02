const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),crypto=require('node:crypto')
const storage=new Map(),cache=new Map()
const day='2026-12-26',k='Adana|1',rows=['A','B'].map((ad,i)=>({ad,raw:{KOD:i+1},morningP:.5}))
let index,blob,offline=false
const ctx={crypto:crypto.webcrypto,Response,AbortController,TextDecoder,setTimeout,clearTimeout,day,today:()=>day,time:()=>'12:00',page:'picks',race:'',url:'',render(){},num:Number,moment:()=>new Date(),data:{plan:{},cards:{[k]:{tip:{pist:'Kum',mesafe:1200}}}},localStorage:{getItem:k=>storage.get(k),setItem:(k,v)=>storage.set(k,v)},caches:{open:async()=>({put:async(k,v)=>cache.set(k,v),match:async k=>cache.get(k)?.clone()})},get:async()=>offline?null:index,fetch:async()=>new Response(blob)}
function init(){
 const v=vm.runInNewContext(fs.readFileSync('web/video.js','utf8')+';raceVideo',{...ctx})
 v.start({names:{},hist:{},w:{}})
 return v
}
function packet(gain,date='20261225'){
 blob=JSON.stringify(rows.map((a,i)=>[String(i+1),a.ad,[date+'_ADANA_1','Kum',1200,'J',i+1,'Takipçi adayı',2,3,0,0,0,0,0,null,55,'',0,0,'T',2,null,1,i?0:gain]]))
 index={'202612':[crypto.createHash('sha256').update(blob).digest('hex'),2]}
}
const score=v=>v.predict(k,rows,2)?.picks.find(([a])=>a.ad==='A')[1]
;(async()=>{
 const v=init()
 packet(1);await v.update();const a=score(v);assert.ok(a>0)
 packet(6);await v.update();const b=score(v);assert.notEqual(b,a)
 packet(9);blob+=' ';await v.update();assert.equal(score(v),b)
 offline=true;const fresh=init();await fresh.update();assert.equal(score(fresh),b)
 offline=false;packet(4,'20261226');await fresh.update();assert.equal(score(fresh),b)
 assert.equal(rows[0].morningP,.5)
 console.log('PASS')
})().catch(e=>{console.error(e);process.exitCode=1})
