# Reading notes for experiment 06

What the published work says about writing what a model learns in context into its weights. Read on 18 December 2026. Each note is a short paraphrase with the arXiv number, and several papers were only partly readable, so check the source before relying on a detail.

## The theory

**Context as an implicit weight change (2507.16003, Google Research).** For one attention-plus-MLP block, running with a context is exactly equivalent to running without it after a rank-1 change to the first MLP weight matrix. The formula uses the difference between the attention output with and without the context. The catch that matters here: the change is different for every query token. Nothing in the result says one change exists that works for all queries at once.

**Consolidation as predictive forgetting (2603.04688).** A theory that offline consolidation improves generalisation by stripping out detail that does not help prediction, and that this has to happen after encoding and not during it. Supported by small simulations, including a frozen 8B model with a refined cache. In that model, early layers changed uniformly and deep layers changed in a token-specific way.

## Compilers: one forward pass from context to adapter

**Doc-to-LoRA (2602.15902, Sakana AI).** A hypernetwork reads a document's activations and emits a rank-8 adapter on each layer's MLP down-projection. It is trained by context distillation: the adapted model without the document must match the base model's output with the document. On SQuAD it reaches roughly 80% of the in-context score. Training the compiler for a 2B model took days on eight large GPUs. Compilers were released for Gemma-2-2B and Qwen3-4B.

**CLAM (2611.20759).** Extends that to a stream of sessions: per-layer activations are compressed into 8 slots per layer, folded in session by session through a learned gate, and decoded into a fixed-size rank-8 adapter. No gradient steps at use time. Tested on 2B to 7B models. It beats retrieval and fine-tuning baselines on two conversational memory benchmarks, and the authors note that gradient-based consolidation degrades on long histories. The evaluation is mostly recall-style questions.

**RPMem (2609.23466).** Same family: encode a session into a fixed-shape memory, merge sessions through a learned gate, decode to an adapter. Its first training stage matches the model's next-token distribution with and without the session in context, and matching in that direction worked much better than the reverse. A learned gate (85.5%) far outperformed simple averaging of memories (45–54%). The compiler took an estimated 338 GPU-hours to train. Code is released.

**An independent analysis of Doc-to-LoRA (2611.30825).** The most useful paper for this experiment. Findings: the adapters keep a document's content but do not reliably use it; nearly half of wrong answers were another answer from the same passage, so the content is there but bound to the wrong question; and combining adapters from several documents collapses (at 8 documents, about 0.20 against 0.85 for the same model with the text in context). Raising the rank did not help.

## Gradient-based consolidation

**Language Models Need Sleep (2606.03979, Google Research).** Wake and sleep phases. In sleep, the model as it was before is the teacher, new low-rank experts are added and only they are trained, then a dreaming stage selects self-generated practice that measurably helps. Run on 1B to 8B models. The appendix notes that repeated self-distillation can collapse and that related work saw large drops out of distribution.

**Nightly consolidation on a consumer GPU (2605.24657).** Extract facts from the day's conversations, have a large model write 20 varied question-answer exchanges per fact, train a LoRA. It retained 80% of knowledge against 37% for repeated summarising. It measured recall only, not reasoning, and one conversation took about 8 hours on an RTX 5090.

**SCoL (2605.07076).** The model learns where in its own weights to write each context. It learned to favour the last layer, and its choices overlapped the layers that matter most for existing behaviour. Retention over a 100-passage stream was about 20%, against about 1% for naive sequential training.

**LSCP (2604.01951).** Flags surprising passages, has the model question them against what it already knows, and trains with strength tied to how well they hold up. Training on question-and-answer form gave far less rote memorisation than training on the passage. Its check is consistency with the model's own beliefs, so a wrong belief passes, and a small model could not tell new information from corrupted information.

**SuRe (2511.22367).** Keep the most surprising sequences for replay, and learn through a fast adapter that is averaged slowly into a slow one.

**ProCL (2605.13162).** A library of small adapter slices, mixed per input by learned attention, then folded into a persistent adapter by a moving average. Low forgetting over 3 to 15 tasks. It reports no measure of earlier learning helping later learning.

## What goes wrong, and for how long

**Memorised but not used (2607.08393).** Fine-tuned facts are recalled but fail in multi-step reasoning. By copying internal states between layers, the authors show the fact sits in early or late layers while reasoning needs it in the middle layers. Moving it there by hand lifted chained reasoning from about 0.12 to about 0.36 on average. They call it a routing problem, not a capacity problem, and tested no training method that fixes it.

**Diversity flips memorising into generalising (NeurIPS 2025 workshop, "Do Language Models Robustly Acquire New Knowledge?").** Training on simple facts failed completely at multi-hop use, and increasing the variety of the training data produced a sharp switch to generalisation.

**A hundred updates in a row (2609.06986).** Naive sequential training kept 1.2% after 100 tasks. Combining replay from the previous model, two kinds of anchoring and merging each adapter into the weights reached 34.9%. Replay and merging helped each other more than either alone. Forgetting was delayed, not stopped.

**Self-play with a referee (2505.03335, Absolute Zero).** One model proposes its own tasks, chosen for learning progress, and solves them, with a code executor checking both. No outside data.

## What this means for the experiment

1. The idea of writing context into weights is established and active. Training a compiler is out of reach on one home GPU. Comparing ways of writing is not.
2. The known weakness is the one that matters to Living Mind: what gets written can be recalled but not reasoned with, and several writes interfere.
3. One paper says why: ordinary training puts the knowledge in layers that reasoning does not read from.
4. That suggests a specific, untested-as-far-as-these-notes-go hypothesis. When knowledge is in the context, the model is already using it through its reasoning layers. So matching the model's internal activity with the context present, and not only its outputs or its training text, should place the knowledge where reasoning can reach it.
