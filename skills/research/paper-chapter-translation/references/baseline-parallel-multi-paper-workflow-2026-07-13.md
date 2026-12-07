# Baseline snapshot: parallel multi-paper workflow

Created before the 2026-07-13 workflow patch so the edited section can be restored without reconstructing it from memory.

## Original SKILL.md text

```markdown
## Parallel multi-paper workflow

When the user asks for multiple full-paper translations in one request:

1. Do source identity and PDF/TeX download for all papers first, in parallel where possible.
2. Render PDF pages to images as a layout/figure fallback before translation, especially for scanned or OCR-heavy PDFs.
3. It is acceptable to delegate each paper to a separate background subagent, but treat subagent completion as a draft handoff: verify the actual written files, HTTP routes, and image loading yourself before reporting links.
4. Keep each paper in its own class-level slug:
   - `/home/clawdbot/public/<slug>-translation-assets/`
   - `/home/clawdbot/public/<slug>-translation-desktop/index.html`
5. If OCR cannot reliably recover figures, acoustic tracks, semantic trees, or dense diagrams, preserve them as rendered PDF page images and translate the figure captions plus extraction limitation note.
```
