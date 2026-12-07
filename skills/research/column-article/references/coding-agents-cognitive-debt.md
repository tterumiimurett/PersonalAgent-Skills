# Coding agents, cognitive debt, and “understand to participate”

Session note from a hosted Chinese column built around Simon Willison’s July 2026 archive item “Understand to participate”. Use this when producing future Terumi-facing explainers about coding agents, agentic engineering, AI-assisted programming practice, or cognitive debt.

## Core source anchors

- Simon Willison, “Understand to participate” (2026-07-02): https://simonwillison.net/2026/jul/2/understand-to-participate/
  - Simon highlights Geoffrey Litt’s framing from AI Engineer: humans need to understand code deeply enough to remain active participants with coding agents.
  - Key quote Simon excerpts: “You need a rich set of concepts in your mind to think creatively and fluently about how to move something forward.”
- Simon Willison, July 2026 archive: https://simonwillison.net/2026/Jul/
  - Useful context: the same day also includes Simon’s Datasette Agent / DSPy prompt-evaluation experiment and `llm-coding-agent 0.1a0`, showing the note came from active agentic-engineering practice rather than detached commentary.
- Geoffrey Litt, “Understanding is the new bottleneck”: https://www.geoffreylitt.com/2026/07/02/understanding-is-the-new-bottleneck.html
  - Main distinction: understand to verify vs understand to participate.
  - Techniques: code explainer docs / literate diffs, quizzes as speed regulators, micro-worlds to build intuition, shared spaces for team mental models.
- Margaret-Anne Storey, “How Generative and Agentic AI Shift Concern from Technical Debt to Cognitive Debt”: https://margaretstorey.com/blog/2026/02/09/cognitive-debt/
  - Cognitive debt lives in developers’ minds: teams can lose the theory of what the program is supposed to do, why design decisions were made, and how it can safely change.
  - Anchors to Peter Naur’s “Programming as Theory Building”.
- Vivek Haldar, “Cognitive Debt and the Future of Programming”: https://www.vivekhaldar.com/articles/cognitive-debt-is-leverage/
  - Useful counterpoint: debt can be leverage. Not all forgetting is failure; abstraction is a license to safely forget lower layers.
  - Practical formulation: understand the right layer, at the right time, with the right fidelity.
- Jarred Sumner / Bun, “Rewriting Bun in Rust”: https://bun.com/blog/bun-in-rust
  - Case study for large-scale agentic engineering. Key mechanisms: TypeScript conformance suite, dynamic workflows, split-context adversarial review, and fixing the generation/review loop rather than hand-fixing every emitted line.
- Simon Willison, “Rewriting Bun in Rust” link post: https://simonwillison.net/2026/Jul/8/rewriting-bun-in-rust/
  - Simon’s framing: coding agents change the equation for historically dangerous rewrites, but confidence comes from conformance suites and adversarial review.
- Armin Ronacher, “Better Models: Worse Tools”: https://lucumr.pocoo.org/2026/7/4/better-models-worse-tools/
  - Tool schema / harness angle: stronger models can become worse at non-native tool schemas if post-training strongly adapts them to a dominant, forgiving harness. Keep `tool schema`, `strict mode`, aliases, and hidden harness behavior in the article’s risk model.

## Recommended Chinese column structure

1. Open from Simon’s short July archive item and quote “Understand to participate”.
2. Reframe: the issue is not only whether humans can verify AI-written code; it is whether humans retain the concepts needed to propose the next move.
3. Explain cognitive debt via Storey + Naur: debt is loss of shared system theory, not merely messy source code.
4. Present Geoffrey Litt’s practical mitigations: explainer docs/literate diffs, quizzes, micro-worlds, shared spaces.
5. Add Haldar’s nuance: cognitive debt can be leverage if bounded, priced, and repaid; abstraction lets us forget the right things.
6. Use Bun Rust rewrite as the high-stakes case: agentic engineering can work when conformance suites, dynamic workflows, and adversarial review keep humans participating at the workflow/risk-model level.
7. Add Ronacher’s tool-schema point: cognitive debt can also live in the hidden agent harness, not just the code artifact.
8. Close with a practical checklist for teams.

## Protected terminology

Keep these terms in English unless a Chinese gloss improves readability on first mention:

- coding agent
- cognitive debt
- Understand to participate
- understand to verify / understand to participate
- code explainer docs
- literate diff
- quizzes / speed regulator
- micro-worlds
- conformance suite
- adversarial review
- dynamic workflows
- tool schema
- strict mode
- harness
- DOM
- product-market fit
- technical debt

## Practical checklist to reuse

- Every AI-generated change should have at least one human who can explain why it changed and how to safely change it next.
- Major agent changes should ship with an explainer: background, goal, key concepts, literate diff, risks, and future modification points.
- Use quizzes or walkthroughs as speed regulators so the agent loop does not outrun human understanding.
- Large migrations need a language-independent conformance suite where possible.
- Separate implementer and adversarial reviewer contexts; the reviewer’s job is only to find bugs and mismatches.
- Record agent harness constraints: tool schema, strictness, allowed commands, edit semantics, retry behavior, and unknown-key handling.
- Label which cognitive debt is deliberate leverage, when it will be repaid, and who holds the system theory.

## Verification notes from the session

- For no-figure commentary/explainer posts, the “figure extraction” checklist item is not applicable; instead verify source URLs, source names, and protected terms are present in both desktop and WeChat HTML.
- Browser accessibility snapshots may omit the text inside inline `strong` or `code` nodes in compact form; verify important protected terms with a rendered `document.body.innerText.includes(...)` check rather than relying only on the snapshot.
- Public raw-IP browser checks may show a proxy-layer 502 while direct HTTP to the raw IP returns 200; report the distinction exactly and rely on direct HTTP for hosting status, as already described in the main skill.
