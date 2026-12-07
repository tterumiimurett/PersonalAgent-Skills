# HumanLM and dynamic user-simulation evaluation

## Source anchors

- Paper: **HumanLM: Simulating Users with State Alignment Beats Response Imitation**, https://arxiv.org/abs/2603.03303v1 ; HTML https://arxiv.org/html/2603.03303v1 .
- Official project: https://humanlm.stanford.edu/ .
- Code: https://github.com/zou-group/humanlm .
- Training recipe: https://github.com/ehejin/verl-recipe-humanlm/tree/humanlm/humanlm .

These notes derive from independently reading the paper HTML and PDF, project page, and code README. They are research notes, not evidence that a hosted column was completed or passed QA.

## Method and claim boundaries

HumanLM trains Qwen3-8B with GRPO to generate natural-language latent states along six dimensions: belief, goal, value, stance, emotion, communication. It mixes dimension-specific state generations and full-response generations, rewarding each with the corresponding judge score. At inference it generates responses with reasoning traces; it does not receive the held-out ground-truth response.

The states are **not independently measured human psychology**. They are natural-language hypotheses scored for consistency with real written responses. The judge extracts key points, scores coverage, and penalizes unsupported or conflicting content. Distinguish evidence of improved response alignment from a claim of recovering a person's true internal mental state.

Training judge: GPT-5-mini. Test judge: Claude Haiku 4.5. An alternate Gemini-3-Pro judge check is reported for Politics, not every dataset. Training/test judge separation reduces one source of circularity; it does not eliminate judge dependence.

## Results that require careful reporting

- Humanual spans six domains: News, Book, Opinion, Politics, Chat, Email; about 26k users and 216k responses.
- Table 1 HumanLM scores in that order: 9.55, 18.5, 25.6, 12.6, 6.08, 6.71; reported average 13.2.
- The reported **16.3%** is the mean of per-domain relative gains against each domain's best baseline. It is neither a percentage-point improvement nor the relative difference between two overall-average rows. Recompute when explaining the headline.
- Profiles use at most the earliest 20 training responses, except Chat, where stable user identifiers are absent. Non-Chat splits are chronological by context; Chat uses earlier turns within conversations for training. Do not relabel this as uniformly held-out-user or held-out-conversation generalization.
- The 111-participant study uses 79 Reddit posts: participants provide profiles, write replies, and compare generated text. Overall similarity means are 6.1/5.9/6.5 for Qwen3-think/GRPO-think/HumanLM. Humanlikeness means are 7.4/6.9/7.5. Do not extend the reported similarity significance tests to humanlikeness.
- **Internal numerical inconsistency in v1:** the introduction reports 55.9% mostly similar/nearly identical; section 6 reports 68.6% most similar/nearly identical. Both occur in the PDF as well as HTML. Flag the discrepancy or use unambiguous means/win rates; do not silently select whichever figure supports the story.
- State/response Pearson correlations and checkpoint trajectories are not causal dimension-removal ablations. Do not invent an ablation study from these analyses.

## Applying this to full-duplex evaluation

Classify evaluation designs along separate axes before drawing connections:

1. **Input and feedback:** fixed replay/teacher forcing versus a partner that changes its behavior in response to the tested model.
2. **Modality and clock:** written turn-level responses versus continuous audio with an explicit real-time interaction clock.
3. **Scoring target:** semantic/persona alignment, timing/recovery, grounded task completion, or simulator fidelity.

A benchmark can measure dynamic turn-taking behavior using fixed recordings without being a closed-loop benchmark. Likewise, HumanLM's term **real-time user simulation** describes a live human study, not a demonstrated streaming full-duplex speech simulator.

HumanLM is relevant to the simulator's semantic/user-state layer. Mapping its goals, stance, or emotion into interruption, backchannel, yielding, prosody, or latency is an **engineering hypothesis requiring further validation**, not a result established by the paper. TTS alone does not supply this missing interaction policy.

Useful cross-reading:

- DyaFDB: model × partner × task, with genuine bidirectional continuous audio; distinguishes partner effects from isolated-model scores.
- τ-Voice: grounded task execution and final-state verification with a voice user simulator.
- Prompts versus Rules simulator audit: configured behavior differs from realized behavior; report actual interruption/backchannel opportunities and actions.

For a proposed state-aware speech simulator, evaluate both semantic state fidelity and realized audio behavior, then test whether agent rankings agree with real-user evaluation. Keep this proposed experiment separate from HumanLM's reported experiments.

## Source-review technique

When abstract/introduction, results prose, and figures disagree, inspect the same passages in both rendered HTML and PDF. This distinguishes extraction artifacts from manuscript inconsistencies. Preserve conflicting values with section/page anchors rather than repairing the original by guesswork.
