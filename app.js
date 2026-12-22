const el = selector => document.querySelector(selector);
const status = el('#status'), input = el('input'), results = el('#results');
let data, vectorize, sequence = 0;
const history = new Set();

function quick(query) {
  const terms = query.toLowerCase().match(/[\p{L}\p{M}]+/gu) || [];
  const rows = [...new Set(terms)].filter(t => Object.hasOwn(data.terms,t)).map(t => data.terms[t]);
  if (!rows.length) return null;
  return data.docs.map((_,i) => rows.reduce((sum,row) => sum + row[i],0) / rows.length);
}

function render(doc, score, rank) {
  const card = document.createElement('article');
  card.innerHTML = '<div class="row"><small></small><span></span></div><p></p>';
  card.querySelector('small').textContent = doc.book + ' · ' + doc.section;
  card.querySelector('span').textContent = '#' + rank + '   /   Similarity ' + score.toFixed(3);
  card.querySelector('p').textContent = doc.text;
  card.querySelector('p').lang = doc.language;
  results.append(card);
}

async function search(save=true) {
  const id = ++sequence;
  const query = input.value.trim();
  results.replaceChildren();
  if (!query) return status.textContent = 'Enter a question or choose an example.';
  if (!data) return status.textContent = 'Library unavailable. Reload and try again.';
  status.textContent = 'Searching…';
  const start = performance.now();
  let scores;
  try {
    scores = vectorize ? await vectorize(query) : quick(query);
  } catch {
    if (sequence !== id) return;
    vectorize = null;
    el('#model').textContent = 'Model error. Instant search is active.';
    scores = quick(query);
  }
  if (sequence !== id) return;
  if (!scores) return status.textContent = 'No familiar terms. Try a sample or enable full-query search below.';
  const sorted = data.docs.map((doc,i) => ({doc,score:scores[i]})).sort((a,b) => b.score-a.score);
  sorted.slice(0,3).forEach(({doc,score},i) => render(doc,score,i+1));
  status.textContent = (vectorize ? 'E5-small' : 'Instant search') + ' · 3 of 4 passages · ' + Math.ceil(performance.now()-start) + ' ms';
  if (save) {
    history.delete(query);
    history.add(query);
    if (history.size > 6) history.delete(history.values().next().value);
    el('#recent').replaceChildren(...Array.from(history).reverse().map(q => {
      const b = document.createElement('button');
      b.textContent = q;
      b.style.overflowWrap = 'anywhere';
      return b;
    }));
  }
}

async function loadEncoder() {
  const {pipeline,env} = await import('https://cdn.jsdelivr.net/npm/@huggingface/transformers@3.8.1');
  env.allowLocalModels = false;
  const model = await pipeline('feature-extraction','Xenova/multilingual-e5-small',{
    revision:'761b726dd34fb83930e26aab4e9ac3899aa1fa78', dtype:'q8', device:'wasm'
  });
  const encode = async texts => (await model(texts,{pooling:'mean',normalize:true})).tolist();
  const docs = await encode(data.docs.map(d => 'passage: ' + d.text));
  return async query => {
    const [q] = await encode(['query: ' + query]);
    return docs.map(d => d.reduce((s,v,i) => s + v*q[i],0));
  };
}

el('#enable').onclick = async event => {
  const button = event.target;
  button.disabled = true;
  el('#model').textContent = 'Downloading the encoder… Instant search remains available.';
  try {
    vectorize = await loadEncoder();
    button.hidden = true;
    el('#model').textContent = 'Full-query search active. E5-small compares your entire question with all four passages.';
    search(false);
  } catch (err) {
    console.warn(err.name);
    el('#model').textContent = 'Model unavailable. Instant search remains active.';
    button.disabled = false;
  }
};
el('form').onsubmit = e => { e.preventDefault(); search(); };
document.querySelectorAll('nav').forEach(nav => nav.onclick = e => {
  if (e.target.tagName === 'BUTTON') {input.value = e.target.textContent; search();}
});
try {
  const response = await fetch('./index.json');
  if (!response.ok) throw Error();
  data = await response.json();
  search(false);
} catch {
  status.textContent = 'Could not open the library. Reload to retry.';
}
