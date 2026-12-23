import assert from 'node:assert/strict';
import {supported} from '../site/search.mjs';

// Minimal pairs isolate evidence availability from the retrieval ranking.
const probes = [
 ['How many mugs were on the table?', 'Three mugs sat on the table.', 'Mugs sat on the table.'],
 ['How many sailors were present?', 'Five sailors stood together.', 'Sailors waited for five minutes.'],
 ['How long did the game last?', 'The game lasted an hour.', 'Three students played a game.'],
 ['What date did the ferry leave?', 'The ferry left on 3 March.', 'The ferry left on Monday.'],
 ['What size was the boat?', 'The boat was 12 metres long.', 'The boat was blue.'],
 ['What year was it planted?', 'It was planted in 1972.', 'It was planted in March.'],
 ['Where was the vase made?', 'The vase was made in Goa.', 'The vase broke in Goa.'],
 ['How much did the fruit weigh?', 'The fruit weighed two kilos.', 'She packed the fruit.'],
 ['Who invented the device?', 'A carpenter invented the device.', 'A carpenter borrowed the device.'],
 ['What is her surname?', 'Her surname was Rai.', 'She arrived at dawn.'],
 ['कितने बच्चे आए?', 'चार बच्चे आए।', 'बच्चे आए।'],
 ['कहाँ खरीदा गया?', 'बाजार से खरीदा गया।', 'बाजार में मिला।'],
 ['Kitni der lagegi?', 'Paanch minute lagenge.', 'Ghar ke paas hai.'],
 ['How old was the teacher?', 'The teacher was 31 years old.', 'An old teacher drew a map.']
];
for (const [q,yes,no] of probes) {
  assert.equal(supported(q,yes),true,q+' should pass');
  assert.equal(supported(q,no),false,q+' should decline');
}
console.log(probes.length+' paired evidence checks passed');
