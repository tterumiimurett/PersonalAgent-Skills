# Term Preservation and Figure Workflow Notes

Session-derived guidance for Terumi's paper translations and technical columns.

## Preserve searchability

- Keep author names in the source language/script. Do not transliterate names into Chinese. Examples: `Jingyu Lu`, `Défossez et al.`, `Ji et al.`, `Chen and Yu`.
- Preserve citation display text and bibliography entries in the original language. Translating citation names makes follow-up search hard and creates wrong-looking references.
- Skip translation inside citation DOM nodes such as `cite`, `.ltx_cite`, `.ltx_bib_etal`, bibliography blocks, and author metadata blocks.

## Preserve key technical terms

Default to original English/original language for core technical terms when Chinese is immature, awkward, or harms searchability/readability. Examples:

- `Token`, `Token-level`, `Token stream`, `K-Tokens-per-frame problem`
- `Transformer`, `LLM`, `end-to-end`
- `full-duplex`, `backchannel`, `barge-in`
- `Architectural Hierarchy`, `Interaction Ontology`, `Decision State Machine`, `realization gap`
- Model/system names: `Moshi`, `MinMo`, `FireRedChat`, `OmniFlatten`, `SALMONN-omni`, `Mimi`, `EnCodec`, `SoundStream`, `Kimi-Audio`, `Thinker/Talker`

Use bilingual form only if it improves first-use comprehension; afterward keep the original term.

## Translation build safeguards

For arXiv HTML/LaTeXML translations:

1. Translate visible prose, but skip `script`, `style`, `pre`, `code`, MathML/math containers, SVG, citation nodes, bibliography, author names, URLs, model names, dataset names, and benchmark names.
2. Build a glossary before/while translating and run a post-translation normalization pass. Do not trust generic machine translation for technical terms.
3. Run a bad-term scan before delivery. Common bad outputs to catch:
   - `令牌`, `代币` when `Token` is preferred
   - `变压器` when `Transformer` is meant
   - `法学硕士` when `LLM` is meant
   - translated author surnames or system names, e.g. `莫希`, `敏莫`, `火红聊天`, `思考者`, `说话者`
   - generic UI mistranslations such as `抽象的` for abstract heading
4. Browser-verify final page: images load, no horizontal overflow, no console errors, and the bad-term scan is clean.

## Figure handling

- Prefer original arXiv source figures over PDF page renders.
- If the source figure is PDF/vector and converts cleanly, export SVG and embed it with `<img src="...svg">`. This preserves vector sharpness and keeps payload smaller than high-DPI PNG.
- Use high-resolution PNG/WebP only as fallback for raster-only figures or failed SVG conversion.
- Treat article images pointing at `pages/page-XX.png` as suspicious when source figures exist; those are usually full-page renders and often look blurry.
