# Duplex voice evaluation benchmark notes

Session-derived notes from rewriting an MTR-DuplexBench + τ-Voice article for Terumi. Use when writing reports on full-duplex voice-agent evaluation papers.

## User-facing workflow correction

When Terumi asks a specific methodology question while also requesting an article/report update, do both:

1. Update the hosted article with figures and corrected content.
2. Reply in-chat with a direct, point-by-point answer to the user's questions. Do not only report that the article was updated.

## Figure extraction lesson

For paper comparison reports, especially when modeled on the SALMONN-omni article, extract and embed original figures from each paper/source, not only summarize text.

For arXiv papers:

- Download `https://arxiv.org/src/<id>`.
- Run safe extraction and render source figures.
- If render scripts only convert top-level `figures/*.pdf`, also inspect nested `figures/`, `results/`, and other source subdirectories for additional PDFs used as paper figures.
- Preserve captions in the article and distinguish source figures from blog screenshots/derived charts.

Example figures found in this session:

- MTR-DuplexBench `2511.10262`: `figures/intro_figure_only_one.pdf`, `figures/assistant_response_period.pdf`.
- τ-Voice `2603.13686`: `figures/arch_diagram.pdf`, `figures/audio_pipeline.pdf`, `results/pass_1_headline_simple.pdf`, plus nested example timeline figures.

## MTR-DuplexBench concise technical notes

MTR-DuplexBench is not purely label-free. Better phrasing:

> It reduces manual turn annotation by using ASR/VAD timestamps plus GPT-4o semantic turn segmentation, then evaluates on scenario-encoded tasks with a mix of rule metrics and GPT-4o judges.

Turn segmentation pipeline:

1. Extract timestamped segments from user/assistant channels using Whisper-timestamped + Silero VAD + Whisper medium.
2. Sort both channels by start time.
3. Use GPT-4o to segment user turns from the timestamped transcript.
4. Repeat six times; cluster candidates with at least 30% temporal overlap.
5. Keep candidates with votes > 1 and use median start/end times.
6. Merge remaining overlapping turns.

Pause handling:

- Pause intervals are constructed in the scenario, not inferred by GPT/Gemini.
- A short pause is inserted between two words during TTS synthesis, e.g. `Today is … a sunny day`.
- Success means the model remains silent during the known pause period.

Backchanneling:

- The paper uses a narrow automatic definition: speech segment duration `<1s` and word count `<2`.
- Useful for automation but weak for pragmatic quality: it does not determine whether the acknowledgement was natural, timely, or semantically appropriate.

Open-source status:

- MTR-DuplexBench code: `https://github.com/ZhangHe0918/MTR-DuplexBench`.
- Dataset: `https://huggingface.co/datasets/Jeff0918/MTR-DuplexBench`.
- Paper: `https://arxiv.org/abs/2511.10262`.

## τ-Voice concise technical notes

If the user says “Cow Voice” in this context, likely confirm it is τ-Voice / tau voice rather than treating it as a separate benchmark.

τ-Voice differs from MTR:

- MTR: decomposes full-duplex interaction behavior and multi-round evaluation.
- τ-Voice: evaluates real-world voice agents on grounded customer-service tasks with final database-state verification.

Key points:

- Extends τ-bench / τ²-bench into voice.
- 278 tasks across retail, airline, telecom.
- Uses full-duplex interaction, realistic audio, tool use, and deterministic task completion (`pass@1`).
- Voice user simulator includes accents, background/burst noise, out-of-turn speech, telephony degradation, frame drops, muffling, interruptions, yielding, and backchannels.
- Code: `https://github.com/sierra-research/tau2-bench`.
- Paper: `https://arxiv.org/abs/2603.13686`.
