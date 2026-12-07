# Protected-term full-paper translation workflow

Use for Terumi's faithful paper/article translation pages.

## Key lesson

If a key term/model name is translated incorrectly (for example `Whisper -> 耳语`), do not keep chasing individual strings. Rebuild the translation with term protection so those terms never enter the translator as ordinary prose.

## Pre-translation protection

Before translation, skip or placeholder-protect:

- author names and citation text (`Radford et al.`, `Défossez et al.`, `Chen and Yu`);
- model/product names (`Whisper`, `Moshi`, `MinMo`, `FireRedChat`, `Qwen2.5-Omni`, `GPT-4o`);
- dataset/benchmark/framework names (`Fisher`, `Switchboard`, `FD-Bench`, `MTR-DuplexBench`);
- core technical terms (`Token`, `Transformer`, `LLM`, `backchannel`, `full-duplex`, `realization gap`);
- state labels and ontology/state-machine names (`Idle/Listen/Speak/Wait/Dual`, `T×I×R Interaction Ontology`, `Decision State Machine`);
- URLs, arXiv IDs, equations, MathML annotations, code, and bibliography/reference list entries.

For arXiv HTML, skip translation for `cite`, bibliography sections, `math`, `annotation`, `code`, `pre`, SVG/script/style nodes. Rewrite the visible author block from source metadata if necessary.

## Verification

Verify both raw source and rendered browser text:

- Raw HTML search can miss browser `innerText` generated from split spans or MathML/accessibility annotations.
- Browser `document.body.innerText` can expose rendered bad strings such as `Idle/听/说话/等待/duplex的` even when `outerHTML` no longer contains that exact string.
- When this happens, locate offending text nodes/elements and rewrite the whole caption/paragraph/state-label group rather than repeatedly patching single words.

Minimum bad-term scan for this workflow: `耳语`, `令牌`, `变压器`, `法学硕士`, model-name transliterations, forced author-name translations, placeholder remnants.

Minimum good-term scan: `Whisper`, `Token`, `Transformer`, `LLM`, source-language author names, and cited author names.
