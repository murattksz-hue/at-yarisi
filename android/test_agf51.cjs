const fs=require('fs'), assert=require('node:assert/strict')
const src=fs.readFileSync('web/app.js','utf8')
const apply=eval('('+src.slice(src.indexOf('function applySystemAgf'),src.indexOf('function racePicks'))+')')
const rows=[{ad:'A',model:60,independent:11},{ad:'B',model:40,independent:89}]
const c={piyasa_kaynak:'AGF',goruntu_koşuya_dk:18,ten:[['A',.3],['B',.7]]}
for(const alt of [{ten:[['A',.3]]},{piyasa_kaynak:'GANYAN'},{goruntu_koşuya_dk:0}]){
 assert.equal(apply({...c,...alt},rows),false)
 assert.equal(rows[0].model,60)
}
assert.ok(apply(c,rows))
assert.deepEqual(rows.map(a=>a.model),[30,70])
assert.deepEqual(rows.map(a=>a.independent),[11,89])
console.log('PASS AGF')
