#!/usr/bin/env python3
"""Validate shared Class A semantic renderer components.

Example:
  python validate_canonical_paper_components.py --html out/index.html \
    --source source.html --arxiv-id 2604.21406 --expect data_tables=2 \
    --expect equation_tables=3 --expect footnotes=3
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

from bs4 import BeautifulSoup, Tag


_EXTERNAL_URL_RE = re.compile(r'^https?://')
_MALFORMED_MAILTO_RE = re.compile(r'(?:^|/)mailto:')


def classify_links(article: Tag, document_ids: set[str], arxiv_id: str) -> tuple[list[str], list[object], list[object], list[object]]:
    """Audit all article links in one traversal and parse each URL once."""
    missing_fragment_hrefs: set[str] = set()
    same_paper: list[object] = []
    unsafe_external: list[object] = []
    malformed_mailto: list[object] = []

    for anchor in article.find_all('a', href=True):
        raw_href = anchor.get('href', '')
        href = str(raw_href or '')
        if href.startswith('#') and href[1:] not in document_ids:
            missing_fragment_hrefs.add(href)

        # Fragment and ordinary external links cannot be same-paper arXiv links.
        # Avoid parsing their URLs; internal anchors dominate typical papers.
        if 'arxiv.org' in href:
            parsed = urlsplit(href)
            if parsed.netloc == 'arxiv.org' and f'/html/{arxiv_id}' in parsed.path:
                same_paper.append(anchor.get('href'))
        if _EXTERNAL_URL_RE.match(href) and (
            anchor.get('target') != '_blank'
            or 'noopener' not in (anchor.get('rel') or [])
        ):
            unsafe_external.append(anchor.get('href'))
        if _MALFORMED_MAILTO_RE.search(href) and not href.startswith('mailto:'):
            malformed_mailto.append(anchor.get('href'))

    return sorted(missing_fragment_hrefs), same_paper, unsafe_external, malformed_mailto


def parse_expect(values: list[str]) -> dict[str, int]:
    result: dict[str, int] = {}
    for value in values:
        key, raw = value.split('=', 1)
        result[key] = int(raw)
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('--html', required=True)
    parser.add_argument('--source')
    parser.add_argument('--arxiv-id', required=True)
    parser.add_argument('--figure-manifest')
    parser.add_argument('--expect', action='append', default=[])
    args = parser.parse_args()

    raw = Path(args.html).read_text(encoding='utf-8')
    soup = BeautifulSoup(raw, 'html.parser')
    article = soup.select_one('article.paper-article')
    errors: list[str] = []
    if article is None:
        print(json.dumps({'status':'FAIL','errors':['missing article.paper-article']}, ensure_ascii=False, indent=2))
        return 1

    renderer_meta = soup.select_one('meta[name="paper-renderer"]')
    if renderer_meta is None or renderer_meta.get('content') != 'canonical-paper-renderer-v2':
        errors.append('canonical renderer version marker missing')
    cache_meta = soup.select_one('meta[http-equiv="Cache-Control"]')
    cache_policy = str(cache_meta.get('content', '')) if cache_meta else ''
    if 'no-cache' not in cache_policy or 'no-store' not in cache_policy:
        errors.append('HTML cache-control meta missing no-cache/no-store')

    document_ids = {str(e['id']) for e in soup.select('[id]')}
    article_by_id: dict[str, Tag] = {}
    for element in article.select('[id]'):
        article_by_id.setdefault(str(element['id']), element)
    rendered_ids = set(article_by_id)
    source_ids: set[str] = set()
    if args.source:
        source = BeautifulSoup(Path(args.source).read_text(encoding='utf-8'), 'html.parser')
        source_article = source.select_one('article.ltx_document')
        if source_article is None:
            errors.append('source article.ltx_document missing')
        else:
            source_ids = {e['id'] for e in source_article.select('[id]')}
            missing = sorted(source_ids - rendered_ids)
            if missing:
                errors.append(f'missing source IDs: {missing[:20]}')

    missing_fragments, same_paper, unsafe_external, malformed_mailto = classify_links(
        article, document_ids, args.arxiv_id
    )
    if missing_fragments:
        errors.append(f'missing fragment targets: {missing_fragments[:20]}')
    if same_paper:
        errors.append(f'same-paper arXiv links remain: {same_paper[:10]}')
    if unsafe_external:
        errors.append(f'external links lack target/rel safety: {unsafe_external[:10]}')
    if malformed_mailto:
        errors.append(f'malformed mailto links remain: {malformed_mailto[:10]}')

    if article.select('.ltx_missing_citation'):
        errors.append('unresolved citation keys remain')
    if article.select('.ltx_note_outer,.ltx_note_content'):
        errors.append('raw LaTeXML footnote bodies remain')
    footnote_items = list(article.select('.paper-footnotes li[id]'))
    for item in footnote_items:
        external_links = [
            a
            for a in item.select('a[href]')
            if _EXTERNAL_URL_RE.match(str(a.get('href', '')))
        ]
        text_parts: list[str] = []
        for node in item.contents:
            classes = list(node.get('class') or []) if isinstance(node, Tag) else []
            if 'footnote-backref' in classes:
                continue
            text = node.get_text(' ', strip=True) if hasattr(node, 'get_text') else str(node).strip()
            if text:
                text_parts.append(text)
        non_back_text = ' '.join(text_parts).strip()
        if len(external_links) == 1 and non_back_text == external_links[0].get_text(' ', strip=True):
            item_id = str(item['id'])
            marker = article_by_id.get(item_id + '-ref')
            if marker is None or str(marker.get('href', '')) != str(external_links[0].get('href', '')):
                errors.append(f'URL-only footnote marker does not open its external link directly: {item_id}')
            elif marker.get('target') != '_blank' or 'noopener' not in list(marker.get('rel') or []):
                errors.append(f'URL-only footnote marker lacks safe external-link attributes: {item_id}')
    if any(e.get_text(strip=True) for e in article.select('.ltx_ERROR')):
        errors.append('visible LaTeXML error nodes remain')
    if re.search(r'(?:\\rowcolor|(?:gray|green)!20)', article.get_text(' ', strip=True)):
        errors.append('visible row-color artifact remains')

    data_tables = list(article.select('figure.paper-table'))
    for figure in data_tables:
        caption = figure.find('figcaption', recursive=False)
        scroller = figure.find('div', class_='table-scroll', recursive=False)
        if caption is None:
            errors.append(f'table caption missing/outside component: {figure.get("id")}')
        if scroller is None:
            errors.append(f'table scroller missing: {figure.get("id")}')
        elif scroller.find('table', recursive=False) is None:
            errors.append(f'direct data table missing in scroller: {figure.get("id")}')
        elif scroller.get('tabindex') != '0':
            errors.append(f'table scroller not keyboard focusable: {figure.get("id")}')
        if scroller and scroller.find('figcaption'):
            errors.append(f'caption incorrectly placed inside scroller: {figure.get("id")}')
    if article.select('.table-scroll table.ltx_equation'):
        errors.append('equation table incorrectly treated as data table')

    css = '\n'.join(style.get_text(' ', strip=False) for style in soup.find_all('style'))
    if re.search(r'(?:html|body)[^{]*\{[^}]*overflow-x\s*:\s*hidden', css, re.I | re.S):
        errors.append('global overflow-x:hidden masks component defects')
    if article.select('li[style*="list-style-type:none"] .ltx_tag_item'):
        errors.append('list combines disabled native marker with explicit LaTeXML marker')

    metrics = {
        'source_ids': len(source_ids),
        'rendered_ids': len(rendered_ids),
        'sections': len(article.select('section.ltx_section,section.ltx_subsection')),
        'citation_groups': len(article.select('cite')),
        'bibliography_items': len(article.select('.paper-bibliography li[id]')),
        'footnotes': len(footnote_items),
        'data_tables': len(data_tables),
        'equation_tables': len(article.select('.paper-equation>table.ltx_equation')),
        'svg_figures': len(article.select('figure.paper-figure img[src$=".svg"],figure.paper-figure img[src*=".svg?"]')),
    }
    for key, expected in parse_expect(args.expect).items():
        if metrics.get(key) != expected:
            errors.append(f'{key}: expected {expected}, got {metrics.get(key)}')

    if args.figure_manifest:
        manifest = json.loads(Path(args.figure_manifest).read_text(encoding='utf-8'))
        for item in manifest.get('figures', []):
            if item.get('source_kind') in {'svg','vector-pdf','eps'} and item.get('published_kind') not in {'svg'} and not item.get('fallback_reason'):
                errors.append(f'vector figure lacks SVG or fallback reason: {item.get("source")}')

    report = {'status': 'FAIL' if errors else 'PASS', 'errors': errors, 'metrics': metrics}
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if errors else 0


if __name__ == '__main__':
    raise SystemExit(main())
