// Shared by the UI and the browser evaluation. All scores are local to a query.
const ignored = new Set(`a an the to how when is in of which whose for by what who did was were where do they it from on at after before why with does there use these i my
और को से की के का है हैं क्यों किस किसने क्या ने को में पर था थे थी कहाँ कैसे
mein me ki ke ka kyun kyu kis kisne kya ne ko par tha the thi hai hain kahan kaise`.split(/\s+/));

function words(text) {
  return (text.normalize('NFC').toLowerCase().match(/[\p{L}\p{M}\p{N}]+/gu) || [])
    .filter(t => !ignored.has(t));
}

// Okapi BM25 with k1=1.2, b=.75. Compute a separate, untagged baseline.
function bm25(corpus) {
  const rows = corpus.map(words);
  const average = rows.reduce((n, row) => n + row.length, 0) / rows.length;
  const counts = new Map();
  for (const row of rows) for (const term of new Set(row))
    counts.set(term, (counts.get(term) || 0) + 1);
  return query => rows.map(row => query.reduce((total, term) => {
    const f = row.filter(t => t === term).length;
    if (!f) return total;
    const idf = Math.log((rows.length + 1) / (counts.get(term) + 0.5));
    return total + idf * f * 2.2 / (f + 1.2 * (0.25 + 0.75 * row.length / average));
  }, 0));
}

function scale(values) {
  const min = Math.min(...values), span = Math.max(...values) - min;
  return values.map(x => span ? (x-min)/span : 0);
}

export function order(scores) {
  return scores.map((score,i) => ({score,i})).sort((a,b) => b.score - a.score);
}

export function createSearch(data) {
  const raw = bm25(data.docs.map(d => d.text));
  const documents = data.docs.map((d,i) => d.text + ' ' + data.tags[i].join(' '));
  const tagged = bm25(documents);
  const vocabulary = documents.map(d => new Set(words(d)));
  return (query, embedding) => {
    const terms = [...new Set(words(query))];
    const candidates = terms.filter(t => Object.hasOwn(data.terms, t));
    const sparse = tagged(terms);
    const dense = embedding || data.docs.map((_,i) =>
      candidates.reduce((s,t) => s + data.terms[t][i],0) / Math.max(1,candidates.length));
    const lexical = scale(sparse), semantic = scale(dense);
    const mix = embedding ? 0.7 : 0.4;
    const hybrid = semantic.map((s,i) => mix*s + (1-mix)*lexical[i]);
    const [best,next] = order(hybrid);
    const overlap = terms.filter(t => vocabulary[best.i].has(t)).length;
    const features = [
      Math.max(...dense), Math.max(...sparse), overlap / Math.max(terms.length,1),
      best.score - next.score, overlap
    ];
    return {raw:raw(terms), tagged:sparse, dense, hybrid, features};
  };
}

export function accept(model, features) {
  const logit = features.reduce((sum,x,i) => sum + model.weights[i]*(x-model.mu[i])/model.sd[i], model.bias);
  return logit >= 0;
}

export async function loadEncoder(docs) {
  const {pipeline,env} = await import('https://cdn.jsdelivr.net/npm/@huggingface/transformers@3.8.1');
  env.allowLocalModels = false;
  const model = await pipeline('feature-extraction','Xenova/multilingual-e5-small',{
    revision:'761b726dd34fb83930e26aab4e9ac3899aa1fa78', dtype:'q8', device:'wasm'
  });
  const encode = async texts => (await model(texts,{pooling:'mean',normalize:true})).tolist();
  const bank = await encode(docs.map(d => 'passage: ' + d.text));
  return async query => {
    const [q] = await encode(['query: ' + query]);
    return bank.map(d => d.reduce((s,v,i) => s + v*q[i],0));
  };
}

// A related topic need not supply the requested fact. This conservative,
// collection-specific postfilter runs after the statistical gate.
const facets = [
  [/\b(price|costs?|rate|fare|rupees|charge|fees?|payment|kitne paise|daam|kimat|kiraya|ticket)\b|कीमत|दाम|रुपये|किराय|कितने में|भाव|शुल्क/i, /₹|rupees|रुपये/],
  [/\b(phone|telephone|contact|email|address|postcode|pincode|pin code|pata|gps)\b|पता|फ़ोन|फोन|नंबर|ईमेल/i, /@|\d{6}/],
  [/\b(born|birthday|age|birthplace|aged|umar|umra)\b|जन्म|उम्र|आयु/i, /born|birth|years old|उम्र|जन्म/],
  [/\b(name|naam|called|named)\b|नाम/i, /Mira|नाम/],
  [/\b(brand|manufacturer|company|model number)\b|कंपनी|ब्रांड/i, /brand|company|कंपनी/],
  [/\b(forecast|tomorrow|current|live|today|now|aaj)\b|आज|तापमान|कल /i, /forecast|today|आज/],
  [/\b(schedule|departure|depart|departs|arrives|opening hours|what time|baje)\b|बजे|समय सारणी/i, /\d:\d|noon|dawn|बजे/]
];

export function supported(query, document) {
  return facets.every(([asks, supplies]) => !asks.test(query) || supplies.test(document));
}
