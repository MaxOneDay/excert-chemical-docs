'use strict';
const assert=require('node:assert/strict');
const c=require('../data/cases.json');
const d=require('../data/documents.json');
const n=Object.fromEntries(require('../data/sections.json').map(v=>[String(v.number),v]));
const {norm,results}=require('./search.js')({c,d,n});
const test=[
 ['c','что надо на химию оформить что бы продавать','first-sale'],
 ['c','какой сертификат на косметику','cosmetic-brand'],
 ['c','детский шампунь','child-shampoo'],
 ['c','СГР','cleaner'],['c','3402500000','cleaner'],['c','3402 50 000 0','cleaner'],
 ['c','как проверить СГР','existing-sgr'],['c','паспорт качества','batch'],
 ['c','ПБ','plant'],['c','SDS','eu-sds'],['c','MSDS','eu-sds'],
 ['c','экспорт в ЕС','eu-sds'],['c','Китай','import-sds'],['c','ПБ по ГОСТ','plant'],
 ['c','паспорт отходов','waste'],['c','краски','paint'],['c','новый ГОСТ','pb-update'],
 ['c','Турция','turkish-gbf'],['c','REACH','eu-mixture'],['c','OSHA','uk-us'],
 ['c','сертификат анализа','batch'],['c','раздел 14','shipping'],['c','Этикетка','hazard-label'],
 ['d','реестр СГР','registry'],['d','СГР','sgr'],['d','SDS','sds'],['d','ПБ','pb'],
 ['d','перевозчик','transport'],['d','CoA','quality'],['d','TDS','specification'],
 ['d','KKDİK','turkey'],['c','подготовить паспорт безопасности','plant'],['d','сертификат на косметику','cosmetics'],['c','экспертное заключение','test-gap'],['d','ККДИК','turkey'],['c','SDS для Турции','turkish-gbf'],['c','нет-совпадений-тест',null],['d','вбезсовпадений',null]
];
for(let k=1;k<=16;k++) test.push(['n',String(k),String(k)]);
let failures=0;
for(const [group,q,id] of test) {
 const actual=results(group,'',norm(q))[0]?.[0]??null;
 if(actual!==id){console.error(group,q,actual,'expected',id);failures++}
}
for(const [group,items] of Object.entries({c,d,n})){
 assert.equal(results(group,'','').length,Object.keys(items).length);
 for(const r of Object.values(items)){
  if(r.market) assert.ok(results(group,r.market,'').every(([,item])=>item.market===r.market))
 }
}
assert.equal(failures,0);
console.log(test.length,'top results and empty queries passed; all market filters passed');
