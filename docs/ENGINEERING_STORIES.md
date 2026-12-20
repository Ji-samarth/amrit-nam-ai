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
