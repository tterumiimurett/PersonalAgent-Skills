# LaTeXML float/section nesting repair

Use this when an arXiv HTML conversion keeps all IDs and visible text but later sections become descendants of earlier table/figure floats.

## Failure signature

This is distinct from malformed verbatim/listing nesting. Typical symptoms:

- a numbered table contains the next numbered table as an `ltx_figure_panel`;
- a later subsection, conclusion, limitations, bibliography, or appendices appear as descendants of an earlier table;
- TOC entries duplicate or acquire the wrong heading because `build_toc()` finds a nested later `h2` after a section's direct `h4` is ignored;
- page-level overflow remains zero and screenshots may still look superficially acceptable because CSS stretches nested panels;
- an anchored late-section screenshot has normal text but ancestry is semantically wrong.

## Required detection

Before rendering, compare the authoritative TeX graph with HTML ancestry:

1. Record TeX order for `\\section`, `\\subsection`, `\\appendix`, numbered floats, and bibliography.
2. For every top-level semantic section and numbered float, print its nearest ancestor IDs.
3. Flag any top-level section whose parent is another top-level section, subsection, table, figure panel, or listing rather than the document article.
4. Flag sibling numbered floats that appear as ancestor/descendant in HTML.
5. Check TOC label uniqueness and expected parent-child relationships, not only source-ID preservation.

A source-ID subset PASS does not prove correct ancestry.

## Deterministic repair

Repair after translation patches are applied but before `normalize_components()`:

- keep each existing Tag subtree and source ID;
- extract the known top-level sections/floats into a list in authoritative TeX order;
- append them to the correct parent in that order;
- similarly reparent affected subsections and independent sibling floats;
- never recreate content from text or Markdown;
- never clear malformed ancestor nodes before all semantic descendants have been extracted;
- keep genuinely late floats/listings where TeX places them, even if they follow the final appendix paragraph.

Example pattern:

```python
def reparent(article, parent, ids):
    nodes = []
    for source_id in ids:
        node = article.find(id=source_id)
        if node is None:
            raise RuntimeError(f"missing hierarchy node: {source_id}")
        nodes.append(node)
    for node in nodes:
        node.extract()
    for node in nodes:
        parent.append(node)

reparent(article, article, ["S1", "S2", "S3", "S4", "S5", "bib", "A1", "A2"])
reparent(article, article.find(id="S4"), ["S4.SS1", "S4.T3", "S4.T4", "S4.SS2"])
```

## Release gates

After repair require all of the following:

- every source ID still exists;
- exact expected parent IDs for representative main sections, conclusion, bibliography, and each appendix;
- numbered sibling tables are no longer nested inside one another unless the TeX source genuinely defines panels;
- TOC has no duplicate section labels caused by nested later headings;
- component validator still passes;
- anchored desktop screenshots of one repaired table region and one late appendix show normal reading width, no progressive narrowing, no blank listing boxes, and no overlap/cropping.

Record the hierarchy repair map and its TeX evidence in the run log.