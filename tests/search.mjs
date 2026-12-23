import assert from 'node:assert/strict';
import fs from 'node:fs';
import {createSearch,order,accept,supported} from '../site/search.mjs';
const read = path=>JSON.parse(fs.readFileSync(path));
const data = read('site/index.json'), gates=read('site/gates.json');
const rank = createSearch(data);
function top(q) {
  const {hybrid,features}=rank(q);
  const doc=data.docs[order(hybrid)[0].i];
  return accept(gates.fast, features) && supported(q,doc.text) ? doc.chunk_id : null;
}
assert.equal(top('Where was the blue bowl?'),'demo-1');
assert.equal(top('Shanivar ko crew ne kya kiya?'),'demo-2');
assert.equal(top('रविवार को क्या हुआ?'),'demo-4');
for(const q of ['','qzxv','What is the price of tomatoes in Mumbai?', 'स्कूल का पता क्या है?'])
  assert.equal(top(q),null);
let correct=0, rejected=0;
for(const row of fs.readFileSync('benchmark/questions.tsv','utf8').trim().split('\n')){
  const [split,id,...questions]=row.split('\t');
  if(split!=='test') continue;
  for(const q of questions){
    const result=top(q);
    if(id==='-'&&!result)rejected++;
    if(id!=='-'&&result==='demo-'+id)correct++;
  }
}
const reported=read('benchmark/results.json')['fast.hybrid'].postPolicy;
assert.equal(correct,reported.correctAccepted);
assert.equal(rejected,reported.negativeRejected);
console.log({correct,rejected});
