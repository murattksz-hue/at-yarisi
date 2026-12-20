function formHistory(db,date,name,code){
 const id=code||db.ids?.[name],limit=Number(date.replaceAll('-',''))
 const races=(db.history?.[id]||[]).filter(([d])=>d<limit)
 const marks=(db.video?.[id]||[]).filter(([d])=>d<limit)
 const top=r=>r.filter(([,rank])=>rank>0&&rank<=3).length
 return {starts:races.length,wins:races.filter(([,r])=>r===1).length,top:top(races),
  recent:top(races.slice(-6)),count:Math.min(6,races.length),
  front:marks.filter(([,s])=>s==='ön'||s==='kaçak').length,
  late:marks.filter(([,s])=>s==='atak').length,marks}
}
function formPick(db,date,list,codes={},video=true){
 if(!list?.length||list.some(([n,p])=>!n||!Number.isFinite(p)||p<0))return null
 const stats=list.map(([n])=>formHistory(db,date,n,codes[n]))
 if(!stats.some(s=>s.starts))return null
 const tendency=(s,n)=>n>=2&&n*2>=s.marks.length
 const leaders=stats.filter(s=>tendency(s,s.front)).length
 const scores=list.map(([n,p],i)=>{
  const s=stats[i]
  // Shrink small samples toward the field baseline.
  const baseline=Math.min(1,3/list.length)
  const form=(s.recent-s.count*baseline)/(s.count+6)+(s.top-s.starts*baseline)/(s.starts+20)
  const pace=leaders===1&&tendency(s,s.front)?s.front:leaders>=2&&tendency(s,s.late)?s.late:0
  return [n,p*Math.exp(.25*form+(video ? .04*Math.min(2,pace):0))]
 })
 const total=scores.reduce((sum,[,p])=>sum+p,0)
 if(!total)return null
 return {values:scores.map(([n,p])=>[n,p/total]).sort((a,b)=>b[1]-a[1]),leaders,seen:stats.filter(s=>s.marks.length).length}
}
if(typeof module!=='undefined')module.exports={formPick,formHistory}
