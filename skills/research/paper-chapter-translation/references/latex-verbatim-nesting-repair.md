# Repairing LaTeXML verbatim-nesting corruption in arXiv appendices

Use this when arXiv HTML turns TeX verbatim/listing environments into malformed nested DOM, especially when later appendix sections appear inside a `<code class="ltx_verbatim">` block.

## Detection signals

- Source TeX has several sibling `clawcode`, `verbatim`, `lstlisting`, or `minted` environments, but arXiv HTML shows later `section` elements as descendants of an earlier `<code>`.
- Browser screenshots show progressively narrower appendix columns or many nested warm-paper/code cards.
- Code boxes are blank or contain later headings/prose instead of the literal source.
- Root/body horizontal overflow can still be `0`; this is a hierarchy/width-collapse failure, not necessarily page overflow.
- HTML code-block count may match TeX while contents and ancestry are wrong.

## Source-authoritative repair

1. Record the corruption in the asset audit before modifying the semantic intermediate.
2. Collect appendix sections in source order by stable IDs (for example `A1`, `A1.SS1`, `A2`, …).
3. Detach appendix sections deepest-first so accidental ancestors no longer own later sections.
4. Rebuild parentage deterministically:
   - top-level `A1`…`A5` become article children in source order;
   - for a nested ID, choose the longest existing section-ID prefix as its parent.
5. Consecutive listing blocks may also be nested. Promote each nested code block to follow its accidental code ancestor before replacing contents.
6. Parse every authoritative TeX listing environment in include order. Require the TeX listing count to equal the repaired HTML listing count.
7. Replace each malformed HTML listing body with escaped verbatim TeX content. Preserve the listing element's own stable ID and add a visible title from its TeX options.
8. Inspect prose between adjacent listings. LaTeXML may swallow ordinary paragraphs or cross-reference labels into the preceding code element. Restore that prose from TeX and retain/delegate any stable translation nodes it contains.
9. Keep a deterministic mapping rule: generated IDs inside misparsed verbatim pseudo-DOM are conversion artifacts, not semantic anchors. Semantic invariant validation should retain all IDs outside malformed verbatim plus each listing block's own ID.

## Required validation

- Translation coverage remains exact after repair: every delegated node appears once in staging.
- Section, figure, table, math, citation, reference, and bibliography counts match the semantic source, except only explicitly documented TeX-authoritative repairs.
- Appendix top-level order matches the TeX include graph.
- All listing bodies are non-empty and listing count matches TeX.
- Browser-computed appendix widths stay consistent with the main reading column.
- Inspect a late appendix in the browser; do not validate only the first screen.
- Root/body overflow is zero. For intentionally wide tables, confirm the extending table is inside an `overflow-x:auto` container.
- Take a visual screenshot: numeric overflow probes alone do not detect progressive nested-width collapse.

## Scheduling lesson

Character count alone does not balance section-agent work. Table-fragment-heavy chunks can contain many short nodes and require far more validation/rework. Weight chunking by node count, table density, code/listing density, cross-reference fragmentation, and conceptual difficulty in addition to source characters.
