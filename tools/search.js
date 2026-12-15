/* Local search for the EXCERT guide. No dependencies or network. */
'use strict';
function createSearchIndex(sets){
const d=sets.d;
const norm=v=>String(v).toLocaleLowerCase('ru').replace(/ё/g,'е').replace(/[\u0307]/g,'').replace(/[^\p{L}\d]+/gu,' ').trim();
// Prefer a complete product name, code or document alias over a mention in another checklist.
function score(r,query){
 if(!query)return 1;
 const special=[r.title,r.question,r.topic,r.number,r.ru,r.en,...(r.keywords||[]),...(r.aliases||[])].filter(Boolean).map(norm);
 if(special.includes(query))return 10000;
 if(/^\d[\d ]*$/.test(query)){
  const digits=query.replaceAll(' ','');
  if(r.number)return String(r.number)===digits?10000:0;
  if(special.some(x=>x.replaceAll(' ','')===digits))return 9900;
 }
 const common=new Set('что как бы и а на от с в для по где ли это у мы из или нужно надо какой какие нужна мне можно какой эту чтобы при'.split(' '));
 let words=query.split(' ').filter(t=>!common.has(t));
 if(!words.length)words=query.split(' ');
 const primary=norm(special.join(' ')).split(' ');
 const answer=norm([r.alternative,r.answer,r.red_flag,...(r.steps||[]).map(step=>step.text),...(r.check||[])].filter(Boolean).join(' ')).split(' ');
 const related=norm((r.steps||[]).flatMap(step=>[d[step.document].title,...d[step.document].aliases]).join(' ')).split(' ');
 const grades=words.map(w=>{
  const root=w.length>=5&&/^[а-я]+$/.test(w)?w.slice(0,w.length>6?-2:-1):w;
  const near=v=>root.length>=3&&v.startsWith(root);
  return primary.includes(w)?40:primary.some(near)?26:answer.includes(w)?15:answer.some(near)?10:related.includes(w)?5:related.some(near)?3:0
 });
 if(grades.includes(0))return 0;
 const phrase=special.some(x=>x.includes(query))?80:0;
 return phrase+grades.reduce((a,b)=>a+b,0)
}
function results(kind,m,q){
 return Object.entries(sets[kind]).filter(([,r])=>!m||m===r.market)
  .map(([id,r])=>[id,r,score(r,q)]).filter(row=>row[2]>0).sort((a,b)=>b[2]-a[2])
}
return {norm,results};
}
if(typeof module!=='undefined' && module.exports)module.exports=createSearchIndex;
