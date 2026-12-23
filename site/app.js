import {createSearch, loadEncoder, order, accept, supported} from './search.mjs';
const el = selector => document.querySelector(selector);
const status = el('#status'), input = el('input'), results = el('#results');
let data, rank, gates, vectorize, sequence = 0;
const history = new Set();

function render(doc, score, rank) {
  const card = document.createElement('article');
  card.innerHTML = '<div class="row"><small></small><span></span></div><p></p>';
  card.querySelector('small').textContent = doc.book + ' · ' + doc.section;
  card.querySelector('span').textContent = '#' + rank + '   /   Rank score ' + score.toFixed(2);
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
  let embedding;
  try {
    if (vectorize) embedding = await vectorize(query);
  } catch {
    if (sequence !== id) return;
    vectorize = null;
    el('#model').textContent = 'Model error. Instant search is active.';
    el('#enable').hidden = false;
    el('#enable').disabled = false;
  }
  if (sequence !== id) return;
  const {hybrid, features} = rank(query, embedding);
  const sorted = order(hybrid), top = data.docs[sorted[0].i];
  const model = embedding ? gates.full : gates.fast;
  if (!accept(model, features) || !supported(query, top.text)) {
    status.textContent = 'Insufficient evidence in this library. Try another detail or a sample question.';
    return;
  }
  sorted.slice(0,3).forEach(({i,score},idx) => render(data.docs[i],score,idx+1));
  status.textContent = (embedding ? 'E5-small hybrid' : 'Instant hybrid') + ' · 3 of ' + data.docs.length + ' passages · ' + Math.ceil(performance.now()-start) + ' ms';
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

el('#enable').onclick = async event => {
  const button = event.target;
  button.disabled = true;
  el('#model').textContent = 'Downloading the encoder… Instant search remains available.';
  try {
    vectorize = await loadEncoder(data.docs);
    button.hidden = true;
    el('#model').textContent = 'Full-query search active. E5-small compares your entire question with all 36 passages.';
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
  const [library, models] = await Promise.all(['index','gates'].map(async name => {
    const response = await fetch('./' + name + '.json');
    if (!response.ok) throw Error();
    return response.json();
  }));
  rank = createSearch(library);
  gates = models;
  data = library;
  el('#enable').disabled = false;
  search(false);
} catch {
  status.textContent = 'Could not open the library. Reload to retry.';
}
