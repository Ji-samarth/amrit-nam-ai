# Decisions I can defend in an interview

These are retrospective development results. The public sample cannot reproduce the original corpus experiments. Counts refer to source matches or synthetic classification, never user satisfaction.

## 1 · A reassuring number answered the wrong question

**Situation** — A smoke test recovered 10 of 11 known passages, or 90.9%.

**Task** — Decide whether that number could describe a reader's experience.

**Action** — I traced the queries back to the indexed text. Reusing source wording made the task closer to looking up a known line than understanding a paraphrase. I separated index recovery checks from question-based evaluation.

**Result** — I kept the check for broken indexes and stopped using it as an answer-quality claim. A useful relevance set must allow several correct passages.

## 2 · Why I kept the simpler retrieval path

**Situation** — A title-aware fusion experiment matched the target chunk in the first three results on 37 of 68 development questions. Dense retrieval matched six.

**Task** — Determine how much of that advantage depended on clues in generated prompts.

**Action** — I removed explicit title hints where appropriate and reran the comparison on the same development group. I kept blind questions out of tuning.

**Result** — Fusion fell to 13 matches. Readers may genuinely name books, so both conditions matter. Machine-generated target IDs also miss valid alternatives. I left E5 as the default pending blind human review.

## 3 · Repeatable mistakes

**Situation** — An early local judge struggled with partial evidence and memory pressure. A question asking for time and place might only have a time in the passage.

**Task** — Decide whether automated labels could safely replace a large manual grading pass.

**Action** — I split questions into requirements, checked supporting spans and computed grades in code. I compared predictions with predefined synthetic labels on an independent subset and repeated inference with cached decompositions.

**Result** — The two runs agreed on 24 of 24 cases but matched the expected class on only 17. I stopped before large-scale labeling. Consistency can reproduce the same blind spot.

## 4 · Controlling queued work

**Situation** — A handler can take an update off a queue and then wait for an inference slot. Queue length alone hides that work.

**Task** — Limit outstanding updates on a single worker.

**Action** — I held capacity until processing completed and wrote an asynchronous test with one slot. The second producer had to wait after the first dequeue.

**Result** — The test confirmed that completion releases capacity. Backpressure can increase waiting time. The test establishes the queue invariant without estimating live throughput.

## 5 · A script change can change the ranking

**Situation** — A reader might write “Saturday ko crew kya karti thi?” while the passage is in English. Roman Hindi also has several spellings for the same word.

**Task** — Show what multilingual search can do without overstating generalisation.

**Action** — I checked the top passage for that synthetic question and compared the meaning with the passage about the pier. I kept this example separate from the four labelled evaluation questions.

**Result** — The English passage ranked first in the captured run. That single success leaves spelling variation and cross-book recall open for human evaluation.

## 6 · Memory pressure and recovery

**Situation** — The local judging pilot ran into memory pressure. The bot also has two large local models with different usage patterns.

**Task** — Avoid loading speech weights for a text-only session and prevent incomplete indexes from reaching readers.

**Action** — I deferred speech model loading until the first voice request and cached one recognizer. The index builder writes to a fresh location and marks completion only after checking the count. For an interrupted build, choose another unused directory and keep serving the previous complete index.

**Result** — The first voice request pays the loading cost. Both models can stay resident afterwards. The sample index and synthetic speech path ran successfully. I have no measured production RAM saving or automated failover claim.

## 7 · Keeping citations traceable

**Situation** — A generated reference can look convincing even when the page is wrong.

**Task** — Make each citation traceable to the passages retrieved for that request.

**Action** — I required a source position and evidence span, checked the normalized span against that passage and built references from local metadata. Tests cover invalid source claims and attempted citation injection.

**Result** — Unsupported source positions and forged citation markers trigger fallback. A genuine quote may still be misinterpreted. Human review remains necessary to assess semantic support.
