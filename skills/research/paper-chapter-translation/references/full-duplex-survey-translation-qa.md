# Full-Duplex Survey translation QA note

Session context: rebuilding a faithful Chinese desktop translation for arXiv/native HTML `A Survey of Full-Duplex Spoken Dialogue Systems: Architectural Hierarchy, Interaction Ontology, and Decision State Machine` (`arXiv:2606.19453v1`) exposed a recurring QA pattern for DOM-preserving translations.

## Durable lessons

1. **Machine translation cache is not enough.** Even with protected-term lists, Google/deep-translator style output can leak bad rendered terms such as `令牌`, `抽象的`, `这个 https 网址`, malformed `T × \times I × \times R`, translated state names (`闲置的`, `双重的`), and awkward verbs like `发货`.
2. **Rendered text scan matters.** Run bad-term scans against browser-rendered `document.body.innerText`, not only raw HTML. MathML accessibility text and split `<span>` state labels can make bad strings visible only in rendered text.
3. **Patch high-signal sections manually when needed.** For abstract/intro/framework definitions, targeted manual replacement can be better than more global search/replace because MathML and inline spans split phrases like `(ii) T×I×R Interaction Ontology` and `Idle/Listen/Speak/Wait/Dual`.
4. **Keep canonical terms English where searchability matters.** Use `Token`, `Token stream`, `Token-level`, `Tokenizer`, `Transformer`, `full-duplex`, `backchannel`, `barge-in`, `realization gap`, and model/system names in English unless the source itself uses Chinese.
5. **Verify after cleanup.** A minimal browser probe should report: no horizontal overflow, all figures `naturalWidth > 0`, no console errors, and zero hits for the bad-term list used for that paper.

## Example bad-term scan

```js
({
  overflow: document.body.scrollWidth - document.documentElement.clientWidth,
  imageCount: document.images.length,
  images: [...document.images].map(i => ({src:i.src, w:i.naturalWidth, h:i.naturalHeight, complete:i.complete})),
  badTerms: (document.body.innerText.match(/令牌|抽象的|\\times 右|这个 https 网址|闲置的|双重的|\(二\) a|\(三\) a/g) || []),
  title: document.title
})
```

## Practical sequence

1. Rebuild from original DOM/source with protected terms and SVG figures.
2. Run existing cleanup script or global term normalization.
3. Open in browser and run rendered bad-term/overflow/image probe.
4. Manually patch high-signal sections (abstract, introduction, framework definitions, headings) where MathML/span splitting defeated generic replacements.
5. Re-run public HTTP 200 checks and browser probe before reporting done.
