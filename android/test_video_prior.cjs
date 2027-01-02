const fs=require('node:fs'),assert=require('node:assert/strict')
const day='2026-12-29',moment=()=>0,localStorage={getItem:()=>null}
const k='Adana|1',card={},data={cards:{[k]:card}}
const v=eval(fs.readFileSync('web/video.js','utf8')+'\nraceVideo')
const rows=['A','B'].map((ad,i)=>({ad,raw:{KOD:i+1}}))
const h=['20261201_ADANA_1','Kum',1200,'J',1,null,1,5]
v.start({hist:{1:[h],2:[[...h.slice(0,4),2,null,2,5]]},names:{}})
const predict=()=>v.predict(k,rows,2)
const baseline=predict()
for(const p of [null,0,-1,NaN,Infinity]){
 card.independent=[{ad:'A',p:1},{ad:'B',p}]
 assert.deepEqual(predict(),baseline)
}
card.independent=[{ad:'B',p:.99},{ad:'A',p:.01}]
assert.deepEqual(predict(),baseline)
const make=(date,i)=>[date+'_ADANA_1','Kum',1200,'J',i,null,i,5]
const hist={1:[],2:[]}
for(let i=1;i<=15;i++)for(const id of [1,2])hist[id].push(make('202612'+String(i).padStart(2,'0'),id))
const db={hist,names:{A:2},audio:{1:{}}}
v.start(db)
const noAudio=predict()
db.audio[1][h[0]]=15
const scored=predict()
assert.equal(scored.evidence[0].visual,15)
assert.equal(scored.evidence[0].sound,1)
assert.notEqual(scored.picks[0][1],noAudio.picks[0][1])
for(const date of ['20261229','20261230']){
 for(const id of [1,2])hist[id].push(make(date,3-id))
 db.audio[1][date+'_ADANA_1']=15
}
v.start(db)
assert.deepEqual(predict(),scored)
rows.reverse()
assert.deepEqual(predict(),scored)
console.log('PASS history, combined audio, date exclusion, independent score isolation')
