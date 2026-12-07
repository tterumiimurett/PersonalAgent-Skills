# HTML → EPUB 3 export for translated papers

Use this when a completed semantic HTML translation needs a downloadable e-book and no dedicated converter is available.

## Package layout

```text
mimetype
META-INF/container.xml
OEBPS/content.opf
OEBPS/nav.xhtml
OEBPS/content.xhtml
OEBPS/styles.css
OEBPS/images/*
```

Requirements:

- `mimetype` must be the first ZIP member and stored uncompressed;
- its exact content is `application/epub+zip`;
- `container.xml` points to the OPF;
- OPF manifest includes content, nav, CSS, and every image;
- spine includes the reading document;
- content/nav are XML-parseable XHTML;
- use EPUB 3 to retain SVG and MathML where readers support them.

## Conversion discipline

1. Read from the existing final HTML; do not mutate or delete it.
2. Remove browser-only scripts and unsafe event attributes, but preserve authored content, tables, citations, IDs, anchors, and formulas.
3. Copy relative local assets into `OEBPS/images/` and rewrite their `src` paths.
4. Extract page CSS into `styles.css`; add conservative e-reader fallbacks for responsive images, tables, code, and page breaks.
5. Build navigation from stable `h1`/`h2` IDs, creating IDs only when absent.
6. Preserve source metadata and language (`zh-CN`).

## Verification

Check all of the following before delivery:

- ZIP `testzip()` returns no bad member;
- first member is uncompressed `mimetype`;
- container, OPF, nav, and content parse as XML;
- all manifest image files exist;
- expected image count is retained;
- representative late-section headings, technical terms, and source anchors occur in content;
- original HTML still exists unchanged.

## Delivery

Artifact validity and delivery are separate. On Feishu/Lark, if a Unicode filename yields `99992402 field validation failed`, create an ASCII-named copy and send it with:

```bash
hermes send --to 'feishu:<chat_id>' 'MEDIA:/absolute/path/book-zh.epub' --json
```

Only report sent when the result contains `success: true` and a `message_id`.
