# Interactive HTML article translation: preserve upstream layout

Use this when translating long-form web articles whose source page already has strong custom reading experience and interactive visualizations, e.g. Transformer Circuits / Distill-style pages.

## Lesson from the workspace translation session

Do **not** extract the page to Markdown and rebuild a new HTML layout when the user asks for a faithful translation of an already well-designed HTML article. That breaks:

- original reading width and grid layout;
- side table-of-contents behavior;
- custom elements such as `d-article`, `d-contents`, `d-math`;
- interactive figures backed by JS/data/parquet assets;
- formula rendering via site-level scripts.

Instead, mirror the original page and translate text nodes in-place.

## Preferred workflow

1. **Mirror the original HTML and assets**
   - Save the original `index.html` unchanged as `index.original.html`.
   - Download all relative `link[href]`, `script[src]`, `img[src]`, SVG/PNG/CSS/JS assets.
   - Also inspect absolute/root-path dependencies such as `/anthropic-serve/...`; do not assume all deps are under the article directory.

2. **Preserve original DOM structure**
   - Use BeautifulSoup/DOM transformation to replace only user-visible prose text nodes.
   - Do not remove, flatten, or reinterpret custom tags.
   - Do not translate inside `script`, `style`, `noscript`, `template`, `svg`, `pre`, `code`, `math`, or custom math elements such as `d-math`.
   - After translation, restore math nodes from the original HTML if any were touched.

3. **Protect Distill/Transformer Circuits dependencies**
   For Transformer Circuits / Distill-like pages, verify these root assets exist and return 200:
   - `/anthropic-serve/distill.template.v2-relative.js`
   - `/anthropic-serve/katex/katex.min.js`
   - `/anthropic-serve/katex/katex.min.css`
   - `/anthropic-serve/katex/fonts/*`

   Missing `distill.template.v2-relative.js` causes `d-article`, `d-contents`, and `d-math` to render as ordinary inline elements, producing full-width text, detached contents, and broken formulas.

4. **Preserve interactive data**
   - Load the translated page in the browser and inspect console/network for 404s under `data/`.
   - Download missing `.json`, `.parquet`, `.html`, `.css`, and nested assets requested by `bundle.js`.
   - Re-open with a cache-busting query string after adding assets.

5. **Verification by computed style, not visual guesswork**
   Compare original and translated pages with browser console probes:

   ```js
   (() => {
     function info(sel) {
       const e = document.querySelector(sel);
       if (!e) return null;
       const cs = getComputedStyle(e);
       const r = e.getBoundingClientRect();
       return { sel, tag:e.tagName, display:cs.display, width:cs.width,
         maxWidth:cs.maxWidth, fontSize:cs.fontSize, lineHeight:cs.lineHeight,
         rect:{x:r.x,y:r.y,w:r.width,h:r.height} };
     }
     return {
       body:{sw:document.body.scrollWidth,cw:document.documentElement.clientWidth},
       sels:['d-article','d-contents','d-article h2','d-article p','d-math'].map(info),
       badImages:[...document.images].filter(i=>!i.complete||i.naturalWidth===0).length,
       katexScripts:[...document.scripts].map(s=>s.src).filter(s=>s.includes('katex')),
       katexLinks:[...document.querySelectorAll('link')].map(l=>l.href).filter(h=>h.includes('katex'))
     };
   })()
   ```

   For a healthy Transformer Circuits layout, `d-article` should be `display:grid`, body scroll width should not exceed viewport width, and article paragraphs should retain the original readable width (about `704px` at desktop viewport used in the session).

## Pitfalls

- A page can look visually acceptable at the top but still have broken formulas lower down; inspect `d-math` nodes and KaTeX/root assets.
- Browser console warnings from color-caption matching may be harmless after translating figure captions, but 404s for JS/data/math dependencies are not harmless.
- Do not overwrite a previously published URL until the fixed version passes computed-style, image, formula, and interaction checks.
