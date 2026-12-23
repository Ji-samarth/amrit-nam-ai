// Run from the repository root with site/ served on localhost.
import { createRequire } from 'node:module';
import { readFileSync, writeFileSync } from 'node:fs';
import { accept, order, supported } from '../site/search.mjs';
const {chromium} = createRequire(import.meta.url)('playwright');
const questions = readFileSync('benchmark/questions.tsv','utf8').trim().split('\n')
  .flatMap(row => {
    const [split,id,...queries] = row.split('\t');
    return queries.map((q,i)=>({split, target:id==='-'?-1:Number(id)-1, lang:['en','hi','mix'][i], q}));
  });
const docs = JSON.parse(readFileSync('site/index.json')).docs;
const mean = x => x.reduce((sum,v)=>sum+v,0)/x.length;
const round = v => Number(v.toFixed(4));

// L2-regularized logistic regression on standardized development features.
// No relevance labels from the test split enter fit or influence weights.
function fit(dev,mode) {
  const x = dev.map(r => r[mode].features);
  const y = dev.map(r => Number(r.target !== -1));
  const mu = x[0].map((_,j)=>mean(x.map(row=>row[j])));
  const sd = mu.map((m,j)=>Math.sqrt(mean(x.map(row=>(row[j]-m)**2))) || 1);
  const z = x.map(row=>row.map((v,j)=>(v-mu[j])/sd[j]));
  const weights = mu.map(()=>0);
  let bias=0;
  for(let k=0;k<500;k++) {
    const residual = z.map((row,i)=>{
      const s = row.reduce((sum,v,j)=>sum + weights[j]*v,bias);
      return 1/(1+Math.exp(-s))-y[i];
    });
    bias -= 0.15*mean(residual);
    for(let j=0;j<weights.length;j++) {
      weights[j] -= 0.15*(mean(residual.map((v,i)=>v*z[i][j])) + 0.05*weights[j]);
    }
  }
  return {mu,sd,weights,bias};
}

function measure(test,method,model) {
  const [mode,field] = method.split('.');
  const positives = test.filter(q=>q.target>=0);
  const negatives = test.filter(q=>q.target<0);
  const rank = q => {
    const scores = q[mode][field];
    if(Math.max(...scores) === Math.min(...scores)) return Infinity;
    return 1+order(scores).findIndex(d=>d.i===q.target);
  };
  const ranks = positives.map(rank);
  const top1 = rows=>round(mean(rows.map(q=>Number(rank(q)===1))));
  const result = {top1:top1(positives), recall3:round(mean(ranks.map(r=>Number(r<=3)))),
    mrr3:round(mean(ranks.map(r=>r<=3?1/r:0))),
    ndcg3:round(mean(ranks.map(r=>r<=3?1/Math.log2(r+1):0)))};
  for(const lang of ['en','hi','mix'])result[lang]=top1(positives.filter(q=>q.lang===lang));
  if (model) {
    const accepts = q=>accept(model,q[mode].features);
    result.positiveAccepted = positives.filter(accepts).length;
    result.correctAccepted = positives.filter(q=>accepts(q) && rank(q)===1).length;
    result.negativeRejected = negatives.filter(q=>!accepts(q)).length;
    const policy = q => accepts(q) && supported(q.q,docs[order(q[mode][field])[0].i].text);
    result.postPolicy = {positiveAccepted:positives.filter(policy).length,
      correctAccepted:positives.filter(q=>policy(q) && rank(q)===1).length,
      negativeRejected:negatives.filter(q=>!policy(q)).length};
    result.falseAccepts = negatives.filter(accepts).map(q=>q.q);
  }
  return result;
}

const browser = await chromium.launch({channel:'chrome'});
try {
  const page = await browser.newPage();
  await page.goto('http://127.0.0.1:8327/index.json');
  const rows = await page.evaluate(async questions=>{
    const {createSearch,loadEncoder}=await import('/search.mjs');
    const data=await (await fetch('/index.json')).json();
    const search=createSearch(data);
    const encode=await loadEncoder(data.docs);
    for(const row of questions) {
      row.fast=search(row.q);
      row.full=search(row.q,await encode(row.q));
    }
    return questions;
  },questions);
  const dev=rows.filter(r=>r.split==='dev'), test=rows.filter(r=>r.split==='test');
  const gates = {fast:fit(dev,'fast'),full:fit(dev,'full')};
  const results = {};
  for(const method of ['fast.raw','fast.tagged','fast.dense','fast.hybrid','full.dense','full.hybrid']) {
    results[method]=measure(test,method,method.endsWith('hybrid')?gates[method.split('.')[0]]:null);
  }
  writeFileSync('site/gates.json',JSON.stringify(gates,null,2)+'\n');
  writeFileSync('benchmark/results.json',JSON.stringify(results,null,2)+'\n');
  console.table(results);
} finally {await browser.close()}
